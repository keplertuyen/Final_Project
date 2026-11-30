using System.ComponentModel.DataAnnotations;
using System.ComponentModel.DataAnnotations.Schema;

namespace BeautyAI.Domain.Entities;

/// <summary>
/// Thực thể Người dùng (Bảng users) — Tuân thủ DataAnnotation Rubric
/// </summary>
[Table("users")]
public class User
{
    [Key]
    [MaxLength(64)]
    public string Id { get; set; } = Guid.NewGuid().ToString("N")[..8];

    [Required(ErrorMessage = "Họ tên không được để trống")]
    [MaxLength(120)]
    public string Name { get; set; } = string.Empty;

    [Required(ErrorMessage = "Email không được để trống")]
    [EmailAddress(ErrorMessage = "Định dạng Email không hợp lệ")]
    [MaxLength(180)]
    public string Email { get; set; } = string.Empty;

    [Required]
    public string PasswordHash { get; set; } = string.Empty;

    [MaxLength(20)]
    public string Role { get; set; } = "user";

    [MaxLength(20)]
    public string Gender { get; set; } = string.Empty;

    [MaxLength(40)]
    public string SkinType { get; set; } = string.Empty;

    [Phone]
    [MaxLength(20)]
    public string Phone { get; set; } = string.Empty;

    [Url]
    public string? AvatarUrl { get; set; }

    public DateTime CreatedAt { get; set; } = DateTime.UtcNow;
}

/// <summary>
/// Thực thể Sản phẩm (Bảng products) — Giữ khóa chính P473671 tương thích ML
/// </summary>
[Table("products")]
public class Product
{
    [Key]
    [MaxLength(32)]
    public string ProductId { get; set; } = string.Empty;

    [Required]
    [MaxLength(300)]
    public string ProductName { get; set; } = string.Empty;

    [MaxLength(150)]
    public string BrandName { get; set; } = string.Empty;

    [MaxLength(100)]
    public string PrimaryCategory { get; set; } = string.Empty;

    [MaxLength(100)]
    public string SecondaryCategory { get; set; } = string.Empty;

    [MaxLength(100)]
    public string TertiaryCategory { get; set; } = string.Empty;

    [Range(0, 100000)]
    public decimal PriceUsd { get; set; }

    public decimal? SalePriceUsd { get; set; }

    [Range(0, 5)]
    public double Rating { get; set; }

    public int Reviews { get; set; }

    public int LovesCount { get; set; }

    public string Ingredients { get; set; } = string.Empty;

    public string Highlights { get; set; } = string.Empty;

    // Smart Filter Flags (FR-04.1 & FR-04.2)
    public bool IsVegan { get; set; }
    public bool IsCrueltyFree { get; set; }
    public bool IsFragranceFree { get; set; }
    public bool IsParabenFree { get; set; }
    public bool IsAlcoholFree { get; set; }

    [Range(0, 100000)]
    public int StockQuantity { get; set; } = 100;

    [MaxLength(320)]
    public string Slug { get; set; } = string.Empty;
}

/// <summary>
/// Hồ sơ làn da số & Danh sách dị ứng (Digital Skin ID — FR-06.1)
/// </summary>
[Table("skin_profiles")]
public class SkinProfile
{
    [Key]
    [MaxLength(64)]
    public string UserId { get; set; } = string.Empty;

    [Required]
    [MaxLength(40)]
    public string SkinType { get; set; } = "normal";

    public List<string> SkinConcerns { get; set; } = new();

    public List<string> AllergyBlacklist { get; set; } = new();

    public DateTime UpdatedAt { get; set; } = DateTime.UtcNow;
}

/// <summary>
/// Voucher đa tầng (Brand + Platform + Freeship — FR-08.1)
/// </summary>
[Table("vouchers")]
public class Voucher
{
    [Key]
    [MaxLength(40)]
    public string Code { get; set; } = string.Empty;

    [Required]
    [MaxLength(20)]
    public string Type { get; set; } = "platform"; // "brand", "platform", "freeship"

    [Range(0, 100000)]
    public decimal DiscountValueUsd { get; set; }

    [Range(0, 100)]
    public decimal? DiscountPercent { get; set; }

    public decimal MinOrderUsd { get; set; }

    public string? BrandName { get; set; }

    public DateTime ValidFrom { get; set; } = DateTime.UtcNow.AddDays(-30);

    public DateTime ValidTo { get; set; } = DateTime.UtcNow.AddDays(90);

    public bool IsActive { get; set; } = true;
}

/// <summary>
/// Thực thể Đơn hàng hỗ trợ Song tệ VND / USD (FR-09.1 & NFR-07)
/// </summary>
[Table("orders")]
public class Order
{
    [Key]
    [MaxLength(32)]
    public string OrderId { get; set; } = string.Empty;

    [Required]
    [MaxLength(64)]
    public string UserId { get; set; } = string.Empty;

    [Required]
    [MaxLength(10)]
    public string Currency { get; set; } = "VND";

    [Range(1, 1000000)]
    public decimal ExchangeRate { get; set; } = 25400m;

    public decimal SubtotalUsd { get; set; }

    public decimal DiscountUsd { get; set; }

    public decimal TotalUsd { get; set; }

    public decimal TotalVnd { get; set; }

    [MaxLength(30)]
    public string PaymentMethod { get; set; } = "cod"; // "cod" | "vnpay"

    [MaxLength(30)]
    public string PaymentStatus { get; set; } = "pending";

    [Required]
    [MaxLength(150)]
    public string ShippingName { get; set; } = string.Empty;

    [Required]
    [MaxLength(500)]
    public string ShippingAddress { get; set; } = string.Empty;

    [Required]
    [Phone]
    [MaxLength(30)]
    public string ShippingPhone { get; set; } = string.Empty;

    [MaxLength(30)]
    public string Status { get; set; } = "confirmed";

    public DateTime CreatedAt { get; set; } = DateTime.UtcNow;

    public List<OrderItem> Items { get; set; } = new();
}

[Table("order_items")]
public class OrderItem
{
    [Key]
    public int Id { get; set; }

    [Required]
    [MaxLength(32)]
    public string OrderId { get; set; } = string.Empty;

    [Required]
    [MaxLength(32)]
    public string ProductId { get; set; } = string.Empty;

    [MaxLength(300)]
    public string ProductName { get; set; } = string.Empty;

    [Range(1, 999)]
    public int Quantity { get; set; } = 1;

    public decimal PriceUsd { get; set; }

    public decimal PriceVnd { get; set; }
}
