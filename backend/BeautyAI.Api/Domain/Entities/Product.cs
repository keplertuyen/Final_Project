namespace BeautyAI.Api.Domain.Entities;

public class Product
{
    public string ProductId { get; set; } = string.Empty;
    public string ProductName { get; set; } = string.Empty;
    public string BrandName { get; set; } = string.Empty;
    public decimal PriceUsd { get; set; }
    public decimal Rating { get; set; }
    public int ReviewsCount { get; set; }
    public int LovesCount { get; set; }
    public string PrimaryCategory { get; set; } = string.Empty;
    public string SecondaryCategory { get; set; } = string.Empty;
    public string TertiaryCategory { get; set; } = string.Empty;
    public string Ingredients { get; set; } = string.Empty;
    public string Highlights { get; set; } = string.Empty;
    public string ImageUrl { get; set; } = string.Empty;
    public decimal SafetyScore { get; set; }
}
