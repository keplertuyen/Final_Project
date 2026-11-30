using System.Text.Json;
using BeautyAI.Application.Services;
using BeautyAI.Domain.Entities;
using Microsoft.AspNetCore.Mvc;

namespace BeautyAI.WebAPI.Controllers;

[ApiController]
[Route("api/products")]
public class ProductsController : ControllerBase
{
    private readonly ICommerceRepository _repo;

    public ProductsController(ICommerceRepository repo)
    {
        _repo = repo;
    }

    [HttpGet]
    public IActionResult ListProducts(
        [FromQuery] string query = "",
        [FromQuery] string category = "",
        [FromQuery] string brand = "",
        [FromQuery(Name = "min_price")] decimal minPrice = 0,
        [FromQuery(Name = "max_price")] decimal maxPrice = 99999,
        [FromQuery(Name = "min_rating")] double minRating = 0,
        [FromQuery(Name = "skin_type")] string skinType = "",
        [FromQuery(Name = "sort_by")] string sortBy = "rating",
        [FromQuery] int page = 1,
        [FromQuery(Name = "per_page")] int perPage = 20,
        [FromQuery(Name = "highlights_filter")] string highlightsFilter = "",
        [FromQuery(Name = "free_from")] string freeFrom = "",
        [FromQuery(Name = "active_ingredients")] string activeIngredients = "")
    {
        var req = new ProductFilterRequest(
            query, category, brand, minPrice, maxPrice, minRating, skinType,
            sortBy, page, perPage, highlightsFilter, freeFrom, activeIngredients);
        return Ok(_repo.SearchProducts(req));
    }

    [HttpGet("categories")]
    public IActionResult GetCategories() => Ok(new { categories = _repo.GetCategories() });

    [HttpGet("brands")]
    public IActionResult GetBrands() => Ok(new { brands = _repo.GetBrands() });

    [HttpGet("{productId}")]
    public IActionResult GetProduct(string productId)
    {
        var prod = _repo.GetProductById(productId);
        if (prod == null) return NotFound(new { detail = "Sản phẩm không tìm thấy" });
        return Ok(prod);
    }

    [HttpGet("settings/currency")]
    public IActionResult GetCurrencySettings() => Ok(_repo.GetCurrencySettings());

    [HttpPut("settings/currency")]
    public IActionResult UpdateCurrencySettings([FromBody] CurrencyUpdateDto dto) =>
        Ok(_repo.UpdateCurrencySettings(dto.UsdVndRate, dto.DefaultCurrency));
}

public record CurrencyUpdateDto(decimal? UsdVndRate, string? DefaultCurrency);

[ApiController]
[Route("api/vouchers")]
public class VouchersController : ControllerBase
{
    private readonly ICommerceRepository _repo;

    public VouchersController(ICommerceRepository repo)
    {
        _repo = repo;
    }

    [HttpGet]
    public IActionResult ListVouchers() => Ok(new { vouchers = _repo.GetActiveVouchers() });

    [HttpPost("apply-stack")]
    public IActionResult ApplyVoucherStack([FromBody] VoucherStackRequest req)
    {
        var settings = _repo.GetCurrencySettings();
        var result = CommerceDomainService.ApplyStackedVouchers(
            req,
            _repo.GetActiveVouchers(),
            settings.UsdVndRate);
        return Ok(result);
    }
}

[ApiController]
[Route("api/skin-profile")]
public class SkinProfileController : ControllerBase
{
    private readonly ICommerceRepository _repo;

    public SkinProfileController(ICommerceRepository repo)
    {
        _repo = repo;
    }

    [HttpGet("{userId}")]
    public IActionResult GetProfile(string userId) => Ok(_repo.GetSkinProfile(userId));

    [HttpPut("{userId}")]
    public IActionResult UpsertProfile(string userId, [FromBody] SkinProfile profile)
    {
        profile.UserId = userId;
        return Ok(_repo.UpsertSkinProfile(profile));
    }
}

[ApiController]
[Route("api/admin/reports")]
public class AdminReportsController : ControllerBase
{
    private readonly IStoredProcedureService _spService;

    public AdminReportsController(IStoredProcedureService spService)
    {
        _spService = spService;
    }

    [HttpGet("revenue")]
    public IActionResult GetRevenueReport([FromQuery] string period = "quarter") =>
        Ok(new { period_type = period, report = _spService.GetRevenueByPeriod(period) });

    [HttpGet("top-selling")]
    public IActionResult GetTopSelling([FromQuery] int limit = 10) =>
        Ok(new { top_products = _spService.GetTopSellingProducts(limit) });

    [HttpGet("sql-scripts")]
    public IActionResult GetSqlScripts() =>
        Ok(new { database = "PostgreSQL (Supabase)", scripts = _spService.GetPostgresStoredProcedureScripts() });
}

/// <summary>
/// Cổng chuyển tiếp API AI (/api/ai/*) sang dịch vụ FastAPI (:8000) theo kiến trúc lai
/// </summary>
[ApiController]
[Route("api/ai")]
public class AiGatewayController : ControllerBase
{
    private readonly IAiGatewayService _aiGateway;

    public AiGatewayController(IAiGatewayService aiGateway)
    {
        _aiGateway = aiGateway;
    }

    [HttpGet("{**path}")]
    public async Task<IActionResult> ProxyGet(string path)
    {
        var qs = Request.QueryString.HasValue ? Request.QueryString.Value! : "";
        var json = await _aiGateway.ForwardGetAsync($"/api/{path}", qs);
        return Content(json, "application/json");
    }

    [HttpPost("{**path}")]
    public async Task<IActionResult> ProxyPost(string path, [FromBody] JsonElement body)
    {
        var lang = Request.Headers.AcceptLanguage.FirstOrDefault() ?? "vi";
        var json = await _aiGateway.ForwardPostAsync($"/api/{path}", body.GetRawText(), lang);
        return Content(json, "application/json");
    }
}
