"""Protect the offline and cost-safe starting boundary for AWS deployment."""

from pathlib import Path
import json
import unittest


PROJECT_ROOT = Path(__file__).resolve().parents[1]
AWS_DEPLOYMENT_ROOT = PROJECT_ROOT / "deploy" / "aws"


class AwsDeploymentBoundaryTests(unittest.TestCase):
    def setUp(self) -> None:
        self.config = json.loads(
            (AWS_DEPLOYMENT_ROOT / "config.example.json").read_text(encoding="utf-8")
        )

    def test_example_configuration_is_not_approved_for_provisioning(self) -> None:
        self.assertIs(self.config["approval_recorded"], False)

    def test_paid_collection_and_schedules_default_to_disabled(self) -> None:
        self.assertIs(self.config["collection_enabled"], False)
        self.assertIs(self.config["pipeline"]["schedules_enabled"], False)
        self.assertEqual(self.config["pipeline"]["automatic_retries"], 0)

    def test_existing_collection_cost_boundaries_are_preserved(self) -> None:
        self.assertEqual(self.config["pipeline"]["maximum_items"], 5)
        self.assertEqual(self.config["pipeline"]["maximum_actor_cost_usd"], "0.05")

    def test_example_contains_placeholders_not_secret_values(self) -> None:
        for secret_name in self.config["secret_names"].values():
            self.assertTrue(secret_name.startswith("REPLACE_WITH_"))


class AwsNetworkTemplateTests(unittest.TestCase):
    def setUp(self) -> None:
        self.template = (AWS_DEPLOYMENT_ROOT / "network.yaml").read_text(
            encoding="utf-8"
        )

    def test_network_has_two_public_and_two_private_subnets(self) -> None:
        self.assertEqual(self.template.count("Type: AWS::EC2::Subnet\n"), 4)
        self.assertEqual(self.template.count("MapPublicIpOnLaunch: true"), 2)
        self.assertEqual(self.template.count("MapPublicIpOnLaunch: false"), 2)
        self.assertIn("!Select [0, !GetAZs \"\"]", self.template)
        self.assertIn("!Select [1, !GetAZs \"\"]", self.template)

    def test_private_subnets_have_no_internet_or_nat_route(self) -> None:
        self.assertEqual(self.template.count("DestinationCidrBlock: 0.0.0.0/0"), 1)
        self.assertNotIn("AWS::EC2::NatGateway", self.template)
        self.assertIn("PrivateSubnetOneRouteTableAssociation", self.template)
        self.assertIn("PrivateSubnetTwoRouteTableAssociation", self.template)

    def test_security_groups_form_the_intended_trust_chain(self) -> None:
        self.assertIn("SourceSecurityGroupId: !Ref LoadBalancerSecurityGroup", self.template)
        self.assertIn("SourceSecurityGroupId: !Ref EcsTaskSecurityGroup", self.template)
        self.assertIn("FromPort: 8080", self.template)
        self.assertIn("FromPort: 5432", self.template)

    def test_network_template_cannot_start_runtime_or_paid_collection(self) -> None:
        forbidden_resource_types = (
            "AWS::ECS::Service",
            "AWS::ECS::TaskDefinition",
            "AWS::RDS::DBInstance",
            "AWS::Scheduler::Schedule",
            "AWS::ElasticLoadBalancingV2::LoadBalancer",
        )
        for resource_type in forbidden_resource_types:
            with self.subTest(resource_type=resource_type):
                self.assertNotIn(resource_type, self.template)


class AwsDatabaseTemplateTests(unittest.TestCase):
    def setUp(self) -> None:
        self.template = (AWS_DEPLOYMENT_ROOT / "database.yaml").read_text(
            encoding="utf-8"
        )

    def test_database_is_private_encrypted_and_single_az(self) -> None:
        self.assertIn("PubliclyAccessible: false", self.template)
        self.assertIn("StorageEncrypted: true", self.template)
        self.assertIn("MultiAZ: false", self.template)
        self.assertIn("DeletionProtection: true", self.template)

    def test_database_uses_network_stack_isolation_boundaries(self) -> None:
        self.assertIn("${NetworkStackName}-PrivateSubnetIds", self.template)
        self.assertIn("${NetworkStackName}-DatabaseSecurityGroupId", self.template)
        self.assertEqual(self.template.count("Type: AWS::RDS::DBSubnetGroup"), 1)
        self.assertEqual(self.template.count("Type: AWS::RDS::DBInstance"), 1)

    def test_database_password_is_managed_without_plaintext(self) -> None:
        self.assertIn("ManageMasterUserPassword: true", self.template)
        self.assertIn("MasterSecretArn", self.template)
        self.assertNotIn("\n      MasterUserPassword:", self.template)

    def test_database_starts_with_bounded_portfolio_capacity(self) -> None:
        self.assertIn("Default: db.t4g.micro", self.template)
        self.assertIn("Default: 20", self.template)
        self.assertIn('EngineVersion: "17"', self.template)
        self.assertIn("BackupRetentionPeriod: 1", self.template)

    def test_database_template_cannot_start_compute_or_schedules(self) -> None:
        for resource_type in (
            "AWS::ECS::Service",
            "AWS::ECS::TaskDefinition",
            "AWS::Scheduler::Schedule",
            "AWS::ElasticLoadBalancingV2::LoadBalancer",
        ):
            with self.subTest(resource_type=resource_type):
                self.assertNotIn(resource_type, self.template)


if __name__ == "__main__":
    unittest.main()
