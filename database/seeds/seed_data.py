"""
AI Money Machine OS (AMMOS) - Master Database Seed Script
Version: 1.0
Populates initial RBAC Roles, 19 Departments, Core Level 7 Permissions, and System Configs.
"""

import asyncio
import uuid
from sqlalchemy.ext.asyncio import AsyncSession
from backend.database import AsyncSessionFactory
from backend.models.identity import Role, Permission, User
from backend.models.organization import Organization, Department
from backend.models.configuration import SystemConfig, FeatureFlag
from backend.constants import DepartmentID, UserRole


async def seed_database():
    """Master Async Seeder Function"""
    async with AsyncSessionFactory() as session:
        async with session.begin():
            print("🌱 Starting AMMOS Database Seeding Sequence...")

            # 1. Seed RBAC Roles
            roles_to_seed = [
                ("CEO", "Chief Executive Officer — Global Control Authority"),
                ("ADMINISTRATOR", "System Administrator — Infrastructure & Platform Operations"),
                ("DEPARTMENT_DIRECTOR", "AI / Human Department Director Authority"),
                ("TEAM_MEMBER", "Operational Specialist / Specialist AI Account"),
                ("VIEWER", "Read-Only Dashboard Access"),
                ("AUDITOR", "Compliance & Immutable Audit Inspector"),
                ("AI_AGENT", "Autonomous Worker AI Agent Account"),
                ("INTEGRATION_SERVICE", "Service Account for External Platform Connectors"),
            ]

            for role_name, desc in roles_to_seed:
                role_obj = Role(name=role_name, description=desc)
                session.add(role_obj)

            # 2. Seed Master Organization & 19 Departments
            org = Organization(
                name="Your Digital Buddy",
                slug="your-digital-buddy",
                description="Master Enterprise AI Money Machine OS Organization",
            )
            session.add(org)
            await session.flush()

            dept_list = [
                (DepartmentID.DEPT_01_EXECUTIVE.value, "Executive Coordination"),
                (DepartmentID.DEPT_02_RESEARCH.value, "Research Department"),
                (DepartmentID.DEPT_03_PRODUCT_FACTORY.value, "Product Factory"),
                (DepartmentID.DEPT_04_ASSET_MGMT.value, "Asset Management"),
                (DepartmentID.DEPT_05_MARKETPLACE.value, "Marketplace Department"),
                (DepartmentID.DEPT_06_CUSTOMER_SUCCESS.value, "Customer Success"),
                (DepartmentID.DEPT_07_MARKETING.value, "YDB Marketing"),
                (DepartmentID.DEPT_08_PORTFOLIO.value, "Portfolio Department"),
                (DepartmentID.DEPT_09_FINANCE.value, "Finance Department"),
                (DepartmentID.DEPT_10_ANALYTICS.value, "Analytics Department"),
                (DepartmentID.DEPT_11_APPROVAL.value, "Approval Department"),
                (DepartmentID.DEPT_12_KNOWLEDGE.value, "Knowledge Department"),
                (DepartmentID.DEPT_13_LEARNING.value, "Learning Department"),
                (DepartmentID.DEPT_14_NOTIFICATION.value, "Notification Department"),
                (DepartmentID.DEPT_15_SECURITY.value, "Security Department"),
                (DepartmentID.DEPT_16_MONITORING.value, "Monitoring Department"),
                (DepartmentID.DEPT_17_WORKFLOW.value, "Workflow Department"),
                (DepartmentID.DEPT_18_INFRASTRUCTURE.value, "Infrastructure Department"),
                (DepartmentID.DEPT_19_INTEGRATION.value, "Integration Department"),
            ]

            for code, name in dept_list:
                dept_obj = Department(
                    organization_id=org.id,
                    code=code,
                    name=name,
                    description=f"{name} within AMMOS Architecture",
                )
                session.add(dept_obj)

            # 3. Seed System Configs & Feature Flags
            configs_to_seed = [
                ("MIN_QUALITY_SCORE", "75.0", "FLOAT", "Minimum QA Score threshold for automated publishing"),
                ("DEFAULT_CURRENCY", "USD", "STRING", "Platform base currency"),
                ("MAX_RETRY_ATTEMPTS", "3", "INTEGER", "Maximum exponential backoff retry count for Q6"),
            ]
            for key, val, dtype, desc in configs_to_seed:
                cfg = SystemConfig(key=key, value=val, datatype=dtype, description=desc)
                session.add(cfg)

            flag = FeatureFlag(
                flag_key="AUTO_PUBLISH_PREVALIDATED",
                name="Auto-Publish Prevalidated Products (Score >= 75)",
                is_enabled=True,
                rollout_percentage=100,
            )
            session.add(flag)

            print("✅ Database Seeding Sequence Completed Successfully!")


if __name__ == "__main__":
    asyncio.run(seed_database())
