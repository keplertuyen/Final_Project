namespace BeautyAI.Api.Domain.Entities;

public class Order
{
    public Guid Id { get; set; } = Guid.NewGuid();
    public Guid UserId { get; set; }
    public decimal TotalAmountUsd { get; set; }
    public decimal TotalAmountVnd { get; set; }
    public decimal ExchangeRateApplied { get; set; } = 25400m;
    public string PaymentMethod { get; set; } = "COD"; // COD or VNPay
    public string PaymentStatus { get; set; } = "Pending";
    public string OrderStatus { get; set; } = "Processing";
    public string ShippingAddress { get; set; } = string.Empty;
    public DateTime CreatedAt { get; set; } = DateTime.UtcNow;

    public User? User { get; set; }
    public ICollection<OrderItem> Items { get; set; } = new List<OrderItem>();
}
