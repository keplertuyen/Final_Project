using BeautyAI.Domain.Entities;

namespace BeautyAI.Application.Services;

public record ProductFilterRequest(
    string Query = "",
    string Category = "",
    string Brand = "",
    decimal MinPrice = 0,
    decimal MaxPrice = 99999,
    double MinRating = 0,
    string SkinType = "",
    string SortBy = "rating",
    int Page = 1,
    int PerPage = 20,
    string HighlightsFilter = "",
    string FreeFrom = "",
    string ActiveIngredients = ""
);

public record PagedProductResponse(
    int Total,
    int Page,
    int PerPage,
    int TotalPages,
    decimal ExchangeRate,
    IReadOnlyList<ProductDto> Products
);

public record ProductDto(
    string ProductId,
    string ProductName,
    string BrandName,
    string PrimaryCategory,
    decimal PriceUsd,
    decimal PriceVnd,
    double Rating,
    int Reviews,
    int LovesCount,
    string Ingredients,
    string Highlights,
    bool IsVegan,
    bool IsCrueltyFree,
    bool IsFragranceFree,
    bool IsParabenFree
);

public record CurrencySettingsDto(
    decimal UsdVndRate,
    string DefaultCurrency,
    string[] SupportedCurrencies
);

public record VoucherStackRequest(
    decimal SubtotalUsd,
    List<string> VoucherCodes,
    string? BrandName = null
);

public record VoucherStackResult(
    decimal SubtotalUsd,
    decimal DiscountUsd,
    decimal FinalTotalUsd,
    decimal FinalTotalVnd,
    List<string> AppliedCodes,
    List<string> Messages
);

public record RevenuePeriodReportDto(
    string Period,
    int OrderCount,
    decimal TotalRevenueUsd,
    decimal TotalRevenueVnd
);

public interface ICommerceRepository
{
    PagedProductResponse SearchProducts(ProductFilterRequest request);
    ProductDto? GetProductById(string productId);
    IReadOnlyList<string> GetCategories();
    IReadOnlyList<string> GetBrands();
    CurrencySettingsDto GetCurrencySettings();
    CurrencySettingsDto UpdateCurrencySettings(decimal? usdVndRate, string? defaultCurrency);
    SkinProfile GetSkinProfile(string userId);
    SkinProfile UpsertSkinProfile(SkinProfile profile);
    IReadOnlyList<Voucher> GetActiveVouchers();
    Order CreateOrder(Order order);
    IReadOnlyList<Order> GetUserOrders(string userId);
}

public interface IStoredProcedureService
{
    IReadOnlyList<RevenuePeriodReportDto> GetRevenueByPeriod(string periodType = "quarter");
    IReadOnlyList<ProductDto> GetTopSellingProducts(int topK = 10);
    string GetPostgresStoredProcedureScripts();
}

public interface IAiGatewayService
{
    Task<string> ForwardGetAsync(string relativePath, string queryString = "");
    Task<string> ForwardPostAsync(string relativePath, string jsonBody, string acceptLanguage = "vi");
}

/// <summary>
/// Dịch vụ quy đổi tiền tệ Song tệ VND / USD & Xếp chồng Voucher đa tầng (FR-08.1, FR-09.1)
/// </summary>
public static class CommerceDomainService
{
    public const decimal DefaultUsdVndRate = 25400m;

    public static decimal ConvertUsdToVnd(decimal priceUsd, decimal exchangeRate = DefaultUsdVndRate)
    {
        var raw = priceUsd * (exchangeRate > 0 ? exchangeRate : DefaultUsdVndRate);
        return Math.Round(raw / 1000m, 0, MidpointRounding.AwayFromZero) * 1000m;
    }

    public static VoucherStackResult ApplyStackedVouchers(
        VoucherStackRequest req,
        IEnumerable<Voucher> availableVouchers,
        decimal exchangeRate = DefaultUsdVndRate)
    {
        var voucherMap = availableVouchers
            .Where(v => v.IsActive && v.ValidTo >= DateTime.UtcNow)
            .ToDictionary(v => v.Code.ToUpperInvariant(), v => v);

        var appliedTypes = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
        var appliedCodes = new List<string>();
        var messages = new List<string>();
        decimal totalDiscountUsd = 0m;

        foreach (var rawCode in req.VoucherCodes.Distinct(StringComparer.OrdinalIgnoreCase))
        {
            var code = rawCode.Trim().ToUpperInvariant();
            if (!voucherMap.TryGetValue(code, out var voucher))
            {
                messages.Add($"Mã {code} không tồn tại hoặc đã hết hạn.");
                continue;
            }

            if (appliedTypes.Contains(voucher.Type))
            {
                messages.Add($"Đã áp dụng 1 mã thuộc tầng '{voucher.Type}', bỏ qua {code}.");
                continue;
            }

            if (req.SubtotalUsd < voucher.MinOrderUsd)
            {
                messages.Add($"Mã {code} yêu cầu đơn tối thiểu ${voucher.MinOrderUsd:F2}.");
                continue;
            }

            decimal discount = voucher.DiscountPercent.HasValue && voucher.DiscountPercent.Value > 0
                ? Math.Round(req.SubtotalUsd * (voucher.DiscountPercent.Value / 100m), 2)
                : voucher.DiscountValueUsd;

            totalDiscountUsd += discount;
            appliedTypes.Add(voucher.Type);
            appliedCodes.Add(code);
            messages.Add($"Áp dụng thành công mã {code} (-${discount:F2}).");
        }

        var finalUsd = Math.Max(0m, Math.Round(req.SubtotalUsd - totalDiscountUsd, 2));
        var finalVnd = ConvertUsdToVnd(finalUsd, exchangeRate);

        return new VoucherStackResult(
            req.SubtotalUsd,
            Math.Round(totalDiscountUsd, 2),
            finalUsd,
            finalVnd,
            appliedCodes,
            messages
        );
    }
}
