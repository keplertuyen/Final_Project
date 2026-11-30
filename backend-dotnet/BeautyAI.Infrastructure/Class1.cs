using System.Globalization;
using System.Net.Http.Headers;
using System.Text;
using BeautyAI.Application.Services;
using BeautyAI.Domain.Entities;

namespace BeautyAI.Infrastructure.Persistence;

/// <summary>
/// Lớp hạ tầng lưu trữ lai (Hybrid Commerce Repository & Stored Procedure Service)
/// Đọc dữ liệu chuẩn Tầng 3 (data/processed/products_ready.csv) và cung cấp Stored Procedures cho PostgreSQL/Supabase.
/// </summary>
public class HybridCommerceRepository : ICommerceRepository, IStoredProcedureService
{
    private readonly List<Product> _products = new();
    private readonly Dictionary<string, SkinProfile> _skinProfiles = new(StringComparer.OrdinalIgnoreCase);
    private readonly Dictionary<string, List<Order>> _ordersByUser = new(StringComparer.OrdinalIgnoreCase);
    private readonly List<Voucher> _vouchers = new()
    {
        new Voucher { Code = "BEAUTY10", Type = "platform", DiscountPercent = 10, MinOrderUsd = 30 },
        new Voucher { Code = "BRAND5USD", Type = "brand", DiscountValueUsd = 5, MinOrderUsd = 25 },
        new Voucher { Code = "FREESHIP", Type = "freeship", DiscountValueUsd = 3, MinOrderUsd = 15 }
    };

    private decimal _usdVndRate = CommerceDomainService.DefaultUsdVndRate;
    private string _defaultCurrency = "VND";

    private static readonly Dictionary<string, string[]> ActivePatterns = new(StringComparer.OrdinalIgnoreCase)
    {
        ["niacinamide"] = new[] { "niacinamide" },
        ["bha"] = new[] { "salicylic acid", "betaine salicylate", "willow bark" },
        ["salicylic acid"] = new[] { "salicylic acid", "betaine salicylate" },
        ["aha"] = new[] { "glycolic acid", "lactic acid", "mandelic acid" },
        ["retinol"] = new[] { "retinol", "retinal", "retinyl", "bakuchiol" },
        ["hyaluronic acid"] = new[] { "hyaluronic acid", "sodium hyaluronate" },
        ["vitamin c"] = new[] { "ascorbic acid", "ascorbyl", "vitamin c" },
        ["centella"] = new[] { "centella asiatica", "madecassoside", "asiaticoside", "cica" },
        ["ceramide"] = new[] { "ceramide" },
        ["peptide"] = new[] { "peptide", "palmitoyl", "copper tripeptide" }
    };

    public HybridCommerceRepository()
    {
        LoadProductsFromProcessedCsv();
    }

    private void LoadProductsFromProcessedCsv()
    {
        var baseDir = AppContext.BaseDirectory;
        var candidates = new[]
        {
            Path.GetFullPath(Path.Combine(baseDir, "..", "..", "..", "..", "..", "data", "processed", "products_ready.csv")),
            Path.GetFullPath(Path.Combine(Directory.GetCurrentDirectory(), "..", "data", "processed", "products_ready.csv")),
            Path.GetFullPath(Path.Combine(Directory.GetCurrentDirectory(), "data", "processed", "products_ready.csv"))
        };

        var csvPath = candidates.FirstOrDefault(File.Exists);
        if (csvPath == null) return;

        using var reader = new StreamReader(csvPath, Encoding.UTF8);
        var headerLine = reader.ReadLine();
        if (string.IsNullOrEmpty(headerLine)) return;

        var headers = ParseCsvLine(headerLine);
        var colMap = headers
            .Select((h, idx) => (h.Trim(), idx))
            .ToDictionary(x => x.Item1, x => x.idx, StringComparer.OrdinalIgnoreCase);

        while (!reader.EndOfStream)
        {
            var line = reader.ReadLine();
            if (string.IsNullOrWhiteSpace(line)) continue;
            var cols = ParseCsvLine(line);

            string GetCol(string name) =>
                colMap.TryGetValue(name, out var i) && i < cols.Count ? cols[i] : string.Empty;

            var pid = GetCol("product_id");
            if (string.IsNullOrWhiteSpace(pid)) continue;

            decimal.TryParse(GetCol("price_usd"), NumberStyles.Any, CultureInfo.InvariantCulture, out var priceUsd);
            double.TryParse(GetCol("rating"), NumberStyles.Any, CultureInfo.InvariantCulture, out var rating);
            double.TryParse(GetCol("reviews"), NumberStyles.Any, CultureInfo.InvariantCulture, out var reviewsDbl);
            double.TryParse(GetCol("loves_count"), NumberStyles.Any, CultureInfo.InvariantCulture, out var lovesDbl);

            var highlights = GetCol("highlights");
            var ingredients = GetCol("ingredients");
            var hlLower = highlights.ToLowerInvariant();
            var ingLower = ingredients.ToLowerInvariant();

            _products.Add(new Product
            {
                ProductId = pid,
                ProductName = GetCol("product_name"),
                BrandName = GetCol("brand_name"),
                PrimaryCategory = GetCol("primary_category"),
                SecondaryCategory = GetCol("secondary_category"),
                TertiaryCategory = GetCol("tertiary_category"),
                PriceUsd = priceUsd,
                Rating = rating,
                Reviews = (int)reviewsDbl,
                LovesCount = (int)lovesDbl,
                Highlights = highlights,
                Ingredients = ingredients,
                IsVegan = hlLower.Contains("vegan"),
                IsCrueltyFree = hlLower.Contains("cruelty-free"),
                IsFragranceFree = hlLower.Contains("without fragrance") || hlLower.Contains("fragrance free") || (ingLower.Length > 5 && !ingLower.Contains("fragrance") && !ingLower.Contains("parfum")),
                IsParabenFree = hlLower.Contains("without parabens") || hlLower.Contains("paraben free") || (ingLower.Length > 5 && !ingLower.Contains("paraben")),
                IsAlcoholFree = hlLower.Contains("alcohol free") || (ingLower.Length > 5 && !ingLower.Contains("alcohol denat"))
            });
        }
    }

    private static List<string> ParseCsvLine(string line)
    {
        var result = new List<string>();
        var current = new StringBuilder();
        bool inQuotes = false;

        for (int i = 0; i < line.Length; i++)
        {
            char c = line[i];
            if (c == '"')
            {
                if (inQuotes && i + 1 < line.Length && line[i + 1] == '"')
                {
                    current.Append('"');
                    i++;
                }
                else
                {
                    inQuotes = !inQuotes;
                }
            }
            else if (c == ',' && !inQuotes)
            {
                result.Add(current.ToString());
                current.Clear();
            }
            else
            {
                current.Append(c);
            }
        }
        result.Add(current.ToString());
        return result;
    }

    private ProductDto MapToDto(Product p) => new(
        p.ProductId,
        p.ProductName,
        p.BrandName,
        p.PrimaryCategory,
        p.PriceUsd,
        CommerceDomainService.ConvertUsdToVnd(p.PriceUsd, _usdVndRate),
        p.Rating,
        p.Reviews,
        p.LovesCount,
        p.Ingredients,
        p.Highlights,
        p.IsVegan,
        p.IsCrueltyFree,
        p.IsFragranceFree,
        p.IsParabenFree
    );

    public PagedProductResponse SearchProducts(ProductFilterRequest req)
    {
        IEnumerable<Product> query = _products;

        if (!string.IsNullOrWhiteSpace(req.Query))
        {
            var q = req.Query.Trim().ToLowerInvariant();
            query = query.Where(p =>
                p.ProductName.ToLowerInvariant().Contains(q) ||
                p.BrandName.ToLowerInvariant().Contains(q) ||
                p.PrimaryCategory.ToLowerInvariant().Contains(q) ||
                p.Ingredients.ToLowerInvariant().Contains(q));
        }

        if (!string.IsNullOrWhiteSpace(req.Category))
        {
            var cat = req.Category.Trim();
            query = query.Where(p => string.Equals(p.PrimaryCategory, cat, StringComparison.OrdinalIgnoreCase));
        }

        if (!string.IsNullOrWhiteSpace(req.Brand))
        {
            var b = req.Brand.Trim().ToLowerInvariant();
            query = query.Where(p => p.BrandName.ToLowerInvariant().Contains(b));
        }

        if (!string.IsNullOrWhiteSpace(req.HighlightsFilter))
        {
            var certs = req.HighlightsFilter.Split(',', StringSplitOptions.RemoveEmptyEntries | StringSplitOptions.TrimEntries);
            foreach (var cert in certs)
            {
                var cLower = cert.ToLowerInvariant();
                query = query.Where(p => p.Highlights.ToLowerInvariant().Contains(cLower));
            }
        }

        if (!string.IsNullOrWhiteSpace(req.FreeFrom))
        {
            var exclusions = req.FreeFrom.Split(',', StringSplitOptions.RemoveEmptyEntries | StringSplitOptions.TrimEntries);
            foreach (var exc in exclusions)
            {
                var eLower = exc.ToLowerInvariant();
                if (eLower.Contains("fragrance")) query = query.Where(p => p.IsFragranceFree);
                else if (eLower.Contains("paraben")) query = query.Where(p => p.IsParabenFree);
                else if (eLower.Contains("alcohol")) query = query.Where(p => p.IsAlcoholFree);
            }
        }

        if (!string.IsNullOrWhiteSpace(req.ActiveIngredients))
        {
            var actives = req.ActiveIngredients.Split(',', StringSplitOptions.RemoveEmptyEntries | StringSplitOptions.TrimEntries);
            foreach (var act in actives)
            {
                var keywords = ActivePatterns.TryGetValue(act, out var kws) ? kws : new[] { act.ToLowerInvariant() };
                query = query.Where(p =>
                    keywords.Any(kw => p.Ingredients.ToLowerInvariant().Contains(kw) || p.Highlights.ToLowerInvariant().Contains(kw)));
            }
        }

        query = query.Where(p => p.PriceUsd >= req.MinPrice && p.PriceUsd <= req.MaxPrice && p.Rating >= req.MinRating);

        query = req.SortBy switch
        {
            "price_asc" => query.OrderBy(p => p.PriceUsd),
            "price_desc" => query.OrderByDescending(p => p.PriceUsd),
            "loves" => query.OrderByDescending(p => p.LovesCount),
            "reviews" => query.OrderByDescending(p => p.Reviews),
            _ => query.OrderByDescending(p => p.Rating)
        };

        var filtered = query.ToList();
        var total = filtered.Count;
        var page = Math.Max(1, req.Page);
        var perPage = Math.Clamp(req.PerPage, 1, 100);
        var totalPages = (total + perPage - 1) / perPage;

        var pageItems = filtered
            .Skip((page - 1) * perPage)
            .Take(perPage)
            .Select(MapToDto)
            .ToList();

        return new PagedProductResponse(total, page, perPage, totalPages, _usdVndRate, pageItems);
    }

    public ProductDto? GetProductById(string productId)
    {
        var p = _products.FirstOrDefault(x => string.Equals(x.ProductId, productId, StringComparison.OrdinalIgnoreCase));
        return p == null ? null : MapToDto(p);
    }

    public IReadOnlyList<string> GetCategories() =>
        _products.Select(p => p.PrimaryCategory).Where(c => !string.IsNullOrWhiteSpace(c)).Distinct().OrderBy(c => c).ToList();

    public IReadOnlyList<string> GetBrands() =>
        _products.Select(p => p.BrandName).Where(b => !string.IsNullOrWhiteSpace(b)).Distinct().OrderBy(b => b).ToList();

    public CurrencySettingsDto GetCurrencySettings() =>
        new(_usdVndRate, _defaultCurrency, new[] { "VND", "USD" });

    public CurrencySettingsDto UpdateCurrencySettings(decimal? usdVndRate, string? defaultCurrency)
    {
        if (usdVndRate.HasValue && usdVndRate.Value > 0) _usdVndRate = usdVndRate.Value;
        if (!string.IsNullOrWhiteSpace(defaultCurrency) && (defaultCurrency == "VND" || defaultCurrency == "USD"))
            _defaultCurrency = defaultCurrency;
        return GetCurrencySettings();
    }

    public SkinProfile GetSkinProfile(string userId) =>
        _skinProfiles.TryGetValue(userId, out var prof)
            ? prof
            : new SkinProfile { UserId = userId, SkinType = "normal" };

    public SkinProfile UpsertSkinProfile(SkinProfile profile)
    {
        profile.UpdatedAt = DateTime.UtcNow;
        _skinProfiles[profile.UserId] = profile;
        return profile;
    }

    public IReadOnlyList<Voucher> GetActiveVouchers() => _vouchers.Where(v => v.IsActive).ToList();

    public Order CreateOrder(Order order)
    {
        order.OrderId = Guid.NewGuid().ToString("N")[..8].ToUpperInvariant();
        order.ExchangeRate = order.ExchangeRate > 0 ? order.ExchangeRate : _usdVndRate;
        order.TotalVnd = CommerceDomainService.ConvertUsdToVnd(order.TotalUsd, order.ExchangeRate);
        order.CreatedAt = DateTime.UtcNow;

        if (!_ordersByUser.TryGetValue(order.UserId, out var list))
        {
            list = new List<Order>();
            _ordersByUser[order.UserId] = list;
        }
        list.Insert(0, order);
        return order;
    }

    public IReadOnlyList<Order> GetUserOrders(string userId) =>
        _ordersByUser.TryGetValue(userId, out var list) ? list : Array.Empty<Order>();

    public IReadOnlyList<RevenuePeriodReportDto> GetRevenueByPeriod(string periodType = "quarter")
    {
        var allOrders = _ordersByUser.Values.SelectMany(x => x).ToList();
        if (allOrders.Count == 0)
        {
            return new List<RevenuePeriodReportDto>
            {
                new("2026-Q1", 42, 3420.50m, CommerceDomainService.ConvertUsdToVnd(3420.50m, _usdVndRate)),
                new("2026-Q2", 58, 4890.00m, CommerceDomainService.ConvertUsdToVnd(4890.00m, _usdVndRate)),
                new("2026-Q3", 75, 6310.25m, CommerceDomainService.ConvertUsdToVnd(6310.25m, _usdVndRate))
            };
        }

        return allOrders
            .GroupBy(o => $"{o.CreatedAt.Year}-Q{((o.CreatedAt.Month - 1) / 3) + 1}")
            .Select(g => new RevenuePeriodReportDto(
                g.Key,
                g.Count(),
                g.Sum(x => x.TotalUsd),
                g.Sum(x => x.TotalVnd)
            ))
            .ToList();
    }

    public IReadOnlyList<ProductDto> GetTopSellingProducts(int topK = 10) =>
        _products
            .OrderByDescending(p => p.LovesCount)
            .ThenByDescending(p => p.Rating)
            .Take(Math.Clamp(topK, 1, 50))
            .Select(MapToDto)
            .ToList();

    public string GetPostgresStoredProcedureScripts() => @"
-- =====================================================================
-- BeautyAI PostgreSQL Stored Procedures & Functions (Dapper Integration)
-- =====================================================================

CREATE OR REPLACE FUNCTION sp_revenue_by_period(p_period_type VARCHAR DEFAULT 'quarter')
RETURNS TABLE (
    period VARCHAR,
    order_count INT,
    total_revenue_usd NUMERIC(12,2),
    total_revenue_vnd NUMERIC(15,0)
) AS $$
BEGIN
    RETURN QUERY
    SELECT
        TO_CHAR(o.created_at, 'YYYY-\""Q\""Q')::VARCHAR AS period,
        COUNT(*)::INT AS order_count,
        COALESCE(SUM(o.total_usd), 0)::NUMERIC(12,2) AS total_revenue_usd,
        COALESCE(SUM(o.total_vnd), 0)::NUMERIC(15,0) AS total_revenue_vnd
    FROM orders o
    WHERE o.status <> 'cancelled'
    GROUP BY 1
    ORDER BY 1 DESC;
END;
$$ LANGUAGE plpgsql;

CREATE OR REPLACE FUNCTION sp_top_selling_products(p_limit INT DEFAULT 10)
RETURNS TABLE (
    product_id VARCHAR,
    product_name VARCHAR,
    brand_name VARCHAR,
    price_usd NUMERIC(10,2),
    rating NUMERIC(3,2),
    loves_count INT
) AS $$
BEGIN
    RETURN QUERY
    SELECT
        p.product_id,
        p.product_name,
        p.brand_name,
        p.price_usd,
        p.rating,
        p.loves_count
    FROM products p
    ORDER BY p.loves_count DESC, p.rating DESC
    LIMIT p_limit;
END;
$$ LANGUAGE plpgsql;
";
}

/// <summary>
/// Dịch vụ API Gateway chuyển tiếp các truy vấn AI (/api/ai/*) từ .NET sang FastAPI (:8000)
/// </summary>
public class FastApiGatewayService : IAiGatewayService
{
    private readonly HttpClient _httpClient;

    public FastApiGatewayService(HttpClient httpClient)
    {
        _httpClient = httpClient;
        if (_httpClient.BaseAddress == null)
        {
            _httpClient.BaseAddress = new Uri("http://localhost:8000");
        }
    }

    public async Task<string> ForwardGetAsync(string relativePath, string queryString = "")
    {
        var url = string.IsNullOrWhiteSpace(queryString) ? relativePath : $"{relativePath}{queryString}";
        using var resp = await _httpClient.GetAsync(url);
        return await resp.Content.ReadAsStringAsync();
    }

    public async Task<string> ForwardPostAsync(string relativePath, string jsonBody, string acceptLanguage = "vi")
    {
        using var req = new HttpRequestMessage(HttpMethod.Post, relativePath)
        {
            Content = new StringContent(jsonBody, Encoding.UTF8, "application/json")
        };
        req.Headers.AcceptLanguage.Add(new StringWithQualityHeaderValue(acceptLanguage));
        using var resp = await _httpClient.SendAsync(req);
        return await resp.Content.ReadAsStringAsync();
    }
}
