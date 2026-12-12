"""Derives partitioned CSVs and summaries from a GLEIF LEI Level 1 Golden Copy CSV ZIP.
python3 scripts/build.py <path to golden-copy .csv.zip>

Streams the ZIP (the CSV inside is about 5 GB) without extracting it. The ZIP is not kept in
this repository (about 490 MB); archive/ holds its manifest, headers and SHA-256.
"""
import collections, csv, hashlib, io, json, os, sys, zipfile

SRC = sys.argv[1]
manifest = json.load(open('archive/manifest.json'))['data']
EXPECTED_ROWS = manifest['full_file']['csv']['record_count']
MAX_BYTES = 19 * 1024 * 1024  # DataHub git sync skips larger files (47 MB files were not served)

COLS = [  # output name, source column
    ('lei', 'LEI'),
    ('legal_name', 'Entity.LegalName'),
    ('legal_jurisdiction', 'Entity.LegalJurisdiction'),
    ('country', 'Entity.LegalAddress.Country'),
    ('city', 'Entity.LegalAddress.City'),
    ('entity_category', 'Entity.EntityCategory'),
    ('legal_form_code', 'Entity.LegalForm.EntityLegalFormCode'),
    ('entity_status', 'Entity.EntityStatus'),
    ('entity_creation_date', 'Entity.EntityCreationDate'),
    ('registration_status', 'Registration.RegistrationStatus'),
    ('initial_registration_date', 'Registration.InitialRegistrationDate'),
    ('last_update_date', 'Registration.LastUpdateDate'),
    ('next_renewal_date', 'Registration.NextRenewalDate'),
    ('managing_lou', 'Registration.ManagingLOU'),
    ('registration_authority_id', 'Entity.RegistrationAuthority.RegistrationAuthorityID'),
    ('registration_authority_entity_id', 'Entity.RegistrationAuthority.RegistrationAuthorityEntityID'),
]
DATES = {'entity_creation_date', 'initial_registration_date', 'last_update_date', 'next_renewal_date'}

h = hashlib.sha256()
with open(SRC, 'rb') as f:
    for block in iter(lambda: f.read(1 << 20), b''):
        h.update(block)
sha = h.hexdigest()

z = zipfile.ZipFile(SRC)
(name,) = z.namelist()
reader = csv.reader(io.TextIOWrapper(z.open(name), encoding='utf-8', newline=''))
header = next(reader)
idx = [header.index(src) for _, src in COLS]

os.makedirs('data', exist_ok=True)
for f in os.listdir('data'):
    if f.startswith('lei-'):
        os.remove(os.path.join('data', f))

by_year = collections.Counter()           # (year, registration_status)
by_country = collections.Counter()        # (country, registration_status)
status = collections.Counter()
lines = []
for row in reader:
    rec = [row[i] for i in idx]
    for j, (col, _) in enumerate(COLS):
        if col in DATES and rec[j]:
            rec[j] = rec[j][:10]
    lei = rec[0]
    assert len(lei) == 20 and lei.isalnum() and lei == lei.upper(), lei
    buf = io.StringIO()
    csv.writer(buf, lineterminator='\n').writerow(rec)
    lines.append((lei, buf.getvalue()))
    reg = rec[9]
    status[reg] += 1
    by_year[(rec[10][:4], reg)] += 1
    by_country[(rec[3], reg)] += 1
n = len(lines)

# The Golden Copy is not in LEI order: sort, then cut files of at most 45 MB.
lines.sort()
parts, out, size, first, prev, rows_in_part = [], None, 0, None, None, 0
for lei, line in lines:
    assert prev is None or lei > prev, f'duplicate LEI {lei}'
    b = len(line.encode())
    if out is None or size + b > MAX_BYTES:
        if out is not None:
            out.close()
            parts.append({'file': os.path.basename(out.name), 'first_lei': first, 'last_lei': prev, 'rows': rows_in_part})
        out = open(f'data/lei-{len(parts) + 1:02d}.csv', 'w', encoding='utf-8', newline='')
        out.write(','.join(c for c, _ in COLS) + '\n')
        size, first, rows_in_part = 0, lei, 0
    out.write(line)
    size += b
    rows_in_part += 1
    prev = lei
out.close()
parts.append({'file': os.path.basename(out.name), 'first_lei': first, 'last_lei': prev, 'rows': rows_in_part})
assert n == EXPECTED_ROWS, (n, EXPECTED_ROWS)

with open('data/partitions.csv', 'w', newline='') as f:
    wr = csv.DictWriter(f, fieldnames=['file', 'first_lei', 'last_lei', 'rows'], lineterminator='\n')
    wr.writeheader()
    wr.writerows(parts)

statuses = sorted(status)
with open('data/registrations-by-year.csv', 'w', newline='') as f:
    wr = csv.writer(f, lineterminator='\n')
    wr.writerow(['year', 'leis_registered', 'still_issued'])
    for y in sorted({y for y, _ in by_year}):
        tot = sum(v for (yy, s), v in by_year.items() if yy == y)
        wr.writerow([y, tot, by_year[(y, 'ISSUED')]])

with open('data/leis-by-country.csv', 'w', newline='') as f:
    wr = csv.writer(f, lineterminator='\n')
    wr.writerow(['country', 'leis', 'issued', 'lapsed', 'other_status'])
    countries = collections.Counter()
    for (c, s), v in by_country.items():
        countries[c] += v
    for c, tot in sorted(countries.items(), key=lambda kv: (-kv[1], kv[0])):
        iss, lap = by_country[(c, 'ISSUED')], by_country[(c, 'LAPSED')]
        wr.writerow([c, tot, iss, lap, tot - iss - lap])

json.dump({'source_sha256': sha, 'rows': n, 'statuses': dict(status), 'parts': len(parts)}, open('archive/build-summary.json', 'w'), indent=2)
print(n, len(parts), dict(status), sha)
