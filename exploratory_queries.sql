
-- =========================================================
-- 1. TOP 10 COMPANIES BY NET PROFIT
-- =========================================================
SELECT c.company_name, p.year, p.net_profit
FROM profitandloss p
JOIN companies c ON c.id = p.company_id
ORDER BY p.net_profit DESC
LIMIT 10;


-- =========================================================
-- 2. TOP ROE COMPANIES (FROM RATIOS TABLE)
-- =========================================================
SELECT c.company_name, f.return_on_equity_pct
FROM financial_ratios f
JOIN companies c ON c.id = f.company_id
ORDER BY f.return_on_equity_pct DESC
LIMIT 10;


-- =========================================================
-- 3. HIGHEST REVENUE COMPANIES
-- =========================================================
SELECT c.company_name, p.year, p.sales
FROM profitandloss p
JOIN companies c ON c.id = p.company_id
ORDER BY p.sales DESC
LIMIT 10;


-- =========================================================
-- 4. COMPANIES WITH NEGATIVE NET PROFIT (LOSS MAKERS)
-- =========================================================
SELECT c.company_name, p.year, p.net_profit
FROM profitandloss p
JOIN companies c ON c.id = p.company_id
WHERE p.net_profit < 0
ORDER BY p.net_profit ASC;


-- =========================================================
-- 5. STRONG CASHFLOW COMPANIES
-- =========================================================
SELECT c.company_name, cf.year, cf.operating_activity
FROM cashflow cf
JOIN companies c ON c.id = cf.company_id
ORDER BY cf.operating_activity DESC
LIMIT 10;


-- =========================================================
-- 6. COMPANIES WITH HIGH DEBT
-- =========================================================
SELECT c.company_name, f.total_debt_cr
FROM financial_ratios f
JOIN companies c ON c.id = f.company_id
ORDER BY f.total_debt_cr DESC
LIMIT 10;


-- =========================================================
-- 7. MARKET CAP LEADERS
-- =========================================================
SELECT c.company_name, m.year, m.market_cap_crore
FROM market_cap m
JOIN companies c ON c.id = m.company_id
ORDER BY m.market_cap_crore DESC
LIMIT 10;


-- =========================================================
-- 8. DIVIDEND PAYING COMPANIES
-- =========================================================
SELECT c.company_name, f.dividend_payout_ratio_pct
FROM financial_ratios f
JOIN companies c ON c.id = f.company_id
WHERE f.dividend_payout_ratio_pct > 0
ORDER BY f.dividend_payout_ratio_pct DESC;


-- =========================================================
-- 9. SECTOR-WISE COMPANY DISTRIBUTION
-- =========================================================
SELECT broad_sector, COUNT(*) AS total_companies
FROM sectors
GROUP BY broad_sector
ORDER BY total_companies DESC;


-- =========================================================
-- 10. FULL FINANCIAL SNAPSHOT (ADVANCED JOIN)
-- =========================================================
SELECT 
    c.company_name,
    p.year,
    p.sales,
    p.net_profit,
    f.return_on_equity_pct,
    m.market_cap_crore
FROM companies c
JOIN profitandloss p ON c.id = p.company_id
JOIN financial_ratios f ON c.id = f.company_id
JOIN market_cap m ON c.id = m.company_id
LIMIT 20;
