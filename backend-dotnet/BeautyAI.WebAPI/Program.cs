using BeautyAI.Application.Services;
using BeautyAI.Infrastructure.Persistence;

var builder = WebApplication.CreateBuilder(args);

// Đăng ký Clean Architecture Services (Domain / Application / Infrastructure)
builder.Services.AddSingleton<HybridCommerceRepository>();
builder.Services.AddSingleton<ICommerceRepository>(sp => sp.GetRequiredService<HybridCommerceRepository>());
builder.Services.AddSingleton<IStoredProcedureService>(sp => sp.GetRequiredService<HybridCommerceRepository>());
builder.Services.AddHttpClient<IAiGatewayService, FastApiGatewayService>(client =>
{
    var aiBaseUrl = builder.Configuration["AiService:BaseUrl"] ?? "http://localhost:8000";
    client.BaseAddress = new Uri(aiBaseUrl);
});

builder.Services.AddCors(options =>
{
    options.AddPolicy("BeautyAICors", policy =>
    {
        policy
            .WithOrigins(
                "http://localhost:5173",
                "http://localhost:5174",
                "http://localhost:5175",
                "http://localhost:3000",
                "http://127.0.0.1:5173",
                "http://127.0.0.1:5174",
                "http://127.0.0.1:5175")
            .AllowAnyHeader()
            .AllowAnyMethod()
            .AllowCredentials();
    });
});

builder.Services.AddControllers();
builder.Services.AddEndpointsApiExplorer();
builder.Services.AddSwaggerGen();

var app = builder.Build();

if (app.Environment.IsDevelopment())
{
    app.UseSwagger();
    app.UseSwaggerUI();
}

app.UseCors("BeautyAICors");
app.UseAuthorization();
app.MapControllers();

app.MapGet("/api/health", (ICommerceRepository repo) => new
{
    status = "healthy",
    service = "BeautyAI .NET 8 Commerce Core + AI Gateway",
    currency = repo.GetCurrencySettings()
});

app.Run();
