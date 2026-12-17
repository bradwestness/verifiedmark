# MusicStore/Shell/AdminOrderShell

Capability-confined orchestration shell demonstrating `verifiedmark-dotnet/0.1` per-slice `## Permissions` with ASP.NET Core `- Auth:` and `- Tenant:` directives.

## Permissions
- Only: `IAlbumCatalog`, `IOrderRepository`, `IPaymentGateway`, `clock`
- Auth: `policy:AdminOnly`
- Tenant: `required`
