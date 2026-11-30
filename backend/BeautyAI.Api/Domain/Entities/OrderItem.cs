namespace BeautyAI.Api.Domain.Entities;

public class OrderItem
{
    public Guid Id { get; set; } = Guid.NewGuid();
    public Guid OrderId { get; set; }
    public string ProductId { get; set; } = string.Empty;
    public string ProductName { get; set; } = string.Empty;
    public decimal UnitPriceUsd { get; set; }
    public decimal UnitPriceVnd { get; set; }
    public int Quantity { get; set; }

    public Order? Order { get; set; }
}
