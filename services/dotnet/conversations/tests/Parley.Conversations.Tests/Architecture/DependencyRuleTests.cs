using NetArchTest.Rules;

namespace Parley.Conversations.Tests.Architecture;

public sealed class DependencyRuleTests
{
    [Fact]
    public void Domain_depends_only_on_itself()
    {
        var result = Types.InAssembly(typeof(Entity).Assembly)
            .That().ResideInNamespace("Parley.Conversations.Domain")
            .ShouldNot().HaveDependencyOnAny(
                "Parley.Conversations.Features",
                "Parley.Conversations.Infrastructure",
                "Microsoft.AspNetCore",
                "Microsoft.EntityFrameworkCore",
                "Npgsql",
                "Confluent.Kafka")
            .GetResult();

        Assert.True(result.IsSuccessful, string.Join(", ", result.FailingTypeNames ?? []));
    }
}