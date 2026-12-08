-- Audit Data Lab, issue 1: duplicate vendor invoices (DuckDB SQL).
-- Run from the dataset folder:  duckdb < reference_tests/duplicate_invoices.sql
-- Same rules as duplicate_invoices.py; prints the counts of the funnel.

CREATE OR REPLACE TABLE bkpf AS SELECT * FROM read_csv('INPUTS/BKPF.csv', all_varchar = true);
CREATE OR REPLACE TABLE bseg AS SELECT * FROM read_csv('INPUTS/BSEG.csv', all_varchar = true);
CREATE OR REPLACE TABLE lfa1 AS SELECT * FROM read_csv('INPUTS/LFA1.csv', all_varchar = true);
CREATE OR REPLACE TABLE lfb1 AS SELECT * FROM read_csv('INPUTS/LFB1.csv', all_varchar = true);
CREATE OR REPLACE TABLE lfbk AS SELECT * FROM read_csv('INPUTS/LFBK.csv', all_varchar = true);

-- Step 1: vendor lines of invoice documents (KR, RE)
CREATE OR REPLACE TABLE v AS
SELECT s.BUKRS, s.BELNR, s.LIFNR, s.SHKZG, CAST(s.WRBTR AS DECIMAL(15,2)) AS WRBTR, s.AUGBL,
       h.BLART, CAST(h.BLDAT AS DATE) AS BLDAT, coalesce(h.XBLNR, '') AS XBLNR, h.WAERS, coalesce(h.STBLG, '') AS STBLG
FROM bseg s JOIN bkpf h USING (BUKRS, BELNR, GJAHR)
WHERE s.KOART = 'K' AND h.BLART IN ('KR', 'RE');

-- Naive comparison: exact match on company code, vendor, amount, currency and reference
SELECT 'naive exact match pairs' AS step, count(*) AS n
FROM v a JOIN v b ON a.BUKRS = b.BUKRS AND a.LIFNR = b.LIFNR AND a.WRBTR = b.WRBTR AND a.WAERS = b.WAERS
                 AND a.XBLNR = b.XBLNR AND a.BELNR < b.BELNR;

-- Steps 2 to 4: drop reversals and credit notes, clean the reference, set aside references without digits
CREATE OR REPLACE TABLE c AS
SELECT *, ltrim(replace(regexp_replace(upper(XBLNR), '[^0-9A-Z]', '', 'g'), 'O', '0'), '0') AS REF
FROM v WHERE STBLG = '' AND SHKZG <> 'S';
DELETE FROM c WHERE NOT regexp_matches(REF, '[0-9]');

-- Step 5: supplier key, vendors linked by tax number or bank account (transitive closure)
CREATE OR REPLACE TABLE links AS
SELECT a.LIFNR AS x, b.LIFNR AS y FROM lfa1 a JOIN lfa1 b ON a.STCD1 = b.STCD1 AND coalesce(a.STCD1, '') <> ''
UNION SELECT a.LIFNR, b.LIFNR FROM lfbk a JOIN lfbk b ON a.BANKS = b.BANKS AND a.BANKL = b.BANKL AND a.BANKN = b.BANKN;
CREATE OR REPLACE TABLE supplier AS
WITH RECURSIVE r(x, y) AS (SELECT x, y FROM links UNION SELECT r.x, l.y FROM r JOIN links l ON r.y = l.x)
SELECT x AS LIFNR, min(y) AS SUPPLIER FROM r GROUP BY x;

-- Step 6: pairs within 90 days
CREATE OR REPLACE TABLE pairs AS
SELECT a.BUKRS AS BUKRS_A, a.BELNR AS BELNR_A, a.LIFNR AS LIFNR_A, a.XBLNR AS XBLNR_A, a.BLDAT AS BLDAT_A, a.AUGBL AS AUGBL_A,
       b.BUKRS AS BUKRS_B, b.BELNR AS BELNR_B, b.LIFNR AS LIFNR_B, b.XBLNR AS XBLNR_B, b.BLDAT AS BLDAT_B, b.AUGBL AS AUGBL_B,
       a.WRBTR, a.WAERS, sa.SUPPLIER
FROM c a JOIN supplier sa ON sa.LIFNR = a.LIFNR
JOIN c b ON b.WRBTR = a.WRBTR AND b.WAERS = a.WAERS AND b.REF = a.REF AND (a.BUKRS || a.BELNR) < (b.BUKRS || b.BELNR)
JOIN supplier sb ON sb.LIFNR = b.LIFNR AND sb.SUPPLIER = sa.SUPPLIER
WHERE abs(date_diff('day', a.BLDAT, b.BLDAT)) <= 90;
SELECT 'pairs after cleaning, grouping and filters' AS step, count(*) AS n FROM pairs;

-- Step 7: paid twice = both cleared by a payment document (KZ or ZP)
CREATE OR REPLACE TABLE paid AS
SELECT p.* FROM pairs p
JOIN bkpf pa ON pa.BUKRS = p.BUKRS_A AND pa.BELNR = p.AUGBL_A AND pa.BLART IN ('KZ', 'ZP')
JOIN bkpf pb ON pb.BUKRS = p.BUKRS_B AND pb.BELNR = p.AUGBL_B AND pb.BLART IN ('KZ', 'ZP');
SELECT 'pairs paid twice' AS step, count(*) AS n FROM paid;

-- Money paid more than once: per duplicate group, (invoices in group minus 1) times the amount
WITH d AS (SELECT BUKRS_A AS BUKRS, BELNR_A AS BELNR, SUPPLIER, WRBTR, WAERS FROM paid
           UNION SELECT BUKRS_B, BELNR_B, SUPPLIER, WRBTR, WAERS FROM paid),
     g AS (SELECT SUPPLIER, WRBTR, WAERS, count(*) AS n FROM d GROUP BY ALL)
SELECT 'paid more than once' AS step, WAERS, sum((n - 1) * WRBTR) AS amount, max(n) AS largest_group FROM g GROUP BY WAERS;

-- Step 8: active vendor records without the duplicate check flag
WITH act AS (SELECT b.* FROM lfb1 b JOIN lfa1 a USING (LIFNR)
             WHERE coalesce(b.SPERR, '') = '' AND coalesce(a.SPERR, '') = '' AND coalesce(a.LOEVM, '') = '')
SELECT 'share without REPRF' AS step, round(100.0 * count(*) FILTER (WHERE coalesce(REPRF, '') = '') / count(*), 1) AS pct FROM act;

COPY (SELECT * FROM pairs ORDER BY WRBTR DESC) TO 'duplicates_sql.csv' (HEADER);
