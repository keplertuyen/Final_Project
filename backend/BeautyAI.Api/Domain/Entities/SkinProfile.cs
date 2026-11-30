namespace BeautyAI.Api.Domain.Entities;

public class SkinProfile
{
    public Guid Id { get; set; } = Guid.NewGuid();
    public Guid UserId { get; set; }
    public string SkinType { get; set; } = "Normal";
    public string Concerns { get; set; } = string.Empty; // Comma-separated
    public string AllergyBlacklist { get; set; } = string.Empty; // Comma-separated
    public DateTime UpdatedAt { get; set; } = DateTime.UtcNow;

    public User? User { get; set; }
}
