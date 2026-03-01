"""
Example usage script demonstrating RBAC Organization Management System features.

This script shows how to:
1. Create organizations, users, roles, and permissions
2. Assign roles to users
3. Create hierarchical pool structures
4. Check permissions
5. Query the hierarchy
6. Work with pool inheritance

Run this script after setting up the database and running migrations.
"""
import os
import django

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'rbac_project.settings')
django.setup()

from rbac_app.models import User, Organization, Permission, Role, Pool
from rbac_app.managers import RBACManager, PoolManager, OrganizationManager


def print_section(title):
    """Print a formatted section header"""
    print(f"\n{'=' * 60}")
    print(f"  {title}")
    print('=' * 60)


def example_1_basic_organization_setup():
    """Example 1: Create an organization with roles and users"""
    print_section("Example 1: Basic Organization Setup")

    # Create organization
    org = OrganizationManager.create_organization(
        name='Acme Corporation',
        code='ACME',
        description='Sample organization for demonstration'
    )
    print(f"✓ Created organization: {org}")

    # Create users
    user1 = User.objects.create_user(
        username='alice',
        email='alice@acme.com',
        password='secure_password',
        first_name='Alice',
        last_name='Johnson'
    )
    print(f"✓ Created user: {user1}")

    # Create permissions
    read_perm = Permission.objects.get(code='user.read')
    create_perm = Permission.objects.get(code='user.create')

    # Create role with permissions
    role = OrganizationManager.create_role_with_permissions(
        organization=org,
        role_name='User Manager',
        permission_codes=['user.read', 'user.create', 'user.update'],
        description='Can manage users'
    )
    print(f"✓ Created role: {role} with {role.permissions.count()} permissions")

    # Assign role to user
    assignment = RBACManager.assign_role_to_user(user1, org, role)
    print(f"✓ Assigned role to user: {assignment}")

    return org, user1, role


def example_2_permission_checking():
    """Example 2: Check user permissions"""
    print_section("Example 2: Permission Checking")

    org = Organization.objects.get(code='TECH')
    user = User.objects.get(username='john.doe')

    print(f"Checking permissions for {user.username} in {org.code}:")

    # Check specific permissions
    permissions_to_check = [
        'user.create',
        'user.delete',
        'pool.create',
        'organization.manage'
    ]

    for perm_code in permissions_to_check:
        has_perm = RBACManager.user_has_permission(user, org, perm_code)
        status = "✓ HAS" if has_perm else "✗ DOES NOT HAVE"
        print(f"  {status} permission: {perm_code}")

    # Get all permissions
    all_perms = RBACManager.get_user_permissions(user, org)
    print(f"\nTotal permissions: {all_perms.count()}")
    for perm in all_perms:
        print(f"  - {perm.code}: {perm.name}")


def example_3_hierarchical_pools():
    """Example 3: Create and manage hierarchical pools"""
    print_section("Example 3: Hierarchical Pool Structure")

    org = Organization.objects.get(code='TECH')

    # Get existing pool hierarchy
    print(f"Pool hierarchy for {org.name}:")
    tree = PoolManager.get_pool_tree(org)

    def print_tree(node, indent=0):
        """Recursively print tree structure"""
        if isinstance(node, list):
            for item in node:
                print_tree(item, indent)
        else:
            prefix = "  " * indent + ("└─ " if indent > 0 else "")
            print(f"{prefix}{node['name']} (Level {node['level']})")
            if node.get('children'):
                for child in node['children']:
                    print_tree(child, indent + 1)

    print_tree(tree)


def example_4_pool_inheritance():
    """Example 4: Demonstrate pool inheritance"""
    print_section("Example 4: Pool Settings Inheritance")

    org = Organization.objects.get(code='TECH')

    # Find pools in hierarchy
    engineering = Pool.objects.get(name='Engineering', organization=org, parent=None)
    backend = Pool.objects.get(name='Backend', organization=org, parent=engineering)
    api = Pool.objects.get(name='API', organization=org, parent=backend)

    print(f"Pool: {engineering.name}")
    print(f"  Direct settings: {engineering.settings}")
    print(f"  Inherited settings: {engineering.get_inherited_settings()}")

    print(f"\nPool: {backend.name}")
    print(f"  Direct settings: {backend.settings}")
    print(f"  Inherited settings: {backend.get_inherited_settings()}")

    print(f"\nPool: {api.name}")
    print(f"  Direct settings: {api.settings}")
    print(f"  Inherited settings: {api.get_inherited_settings()}")

    # Show inheritance path
    print(f"\nInheritance path for {api.name}:")
    ancestors = api.get_ancestors()
    for i, ancestor in enumerate(reversed(ancestors)):
        print(f"  {i + 1}. {ancestor.name}")
    print(f"  {len(ancestors) + 1}. {api.name} (current)")


def example_5_pool_queries():
    """Example 5: Query pool hierarchy"""
    print_section("Example 5: Pool Hierarchy Queries")

    org = Organization.objects.get(code='TECH')
    engineering = Pool.objects.get(name='Engineering', organization=org, parent=None)
    backend = Pool.objects.get(name='Backend', organization=org, parent=engineering)

    # Get all descendants
    descendants = engineering.get_descendants()
    print(f"Descendants of {engineering.name}:")
    for pool in descendants:
        print(f"  - {pool.name} (Level {pool.level})")

    # Get siblings
    siblings = backend.get_siblings()
    print(f"\nSiblings of {backend.name}:")
    for pool in siblings:
        print(f"  - {pool.name}")

    # Get root
    api = Pool.objects.get(name='API', organization=org)
    root = api.get_root()
    print(f"\nRoot pool of {api.name}: {root.name}")

    # Check relationships
    print(f"\nIs {engineering.name} an ancestor of {api.name}? {engineering.is_ancestor_of(api)}")
    print(f"Is {api.name} a descendant of {engineering.name}? {api.is_descendant_of(engineering)}")


def example_6_moving_pools():
    """Example 6: Move pools in hierarchy"""
    print_section("Example 6: Moving Pools")

    org = Organization.objects.get(code='TECH')

    # Create a new pool
    new_pool = PoolManager.create_pool(
        name='Mobile',
        organization=org,
        description='Mobile development team',
        settings={'platform': 'iOS/Android'}
    )
    print(f"✓ Created new root pool: {new_pool.name}")

    # Move it under Engineering
    engineering = Pool.objects.get(name='Engineering', organization=org, parent=None)
    try:
        PoolManager.move_pool(new_pool, engineering)
        print(f"✓ Moved {new_pool.name} under {engineering.name}")
        print(f"  New path: {Pool.objects.get(id=new_pool.id).path}")
    except ValueError as e:
        print(f"✗ Error moving pool: {e}")


def example_7_organization_statistics():
    """Example 7: Get organization statistics"""
    print_section("Example 7: Organization Statistics")

    organizations = Organization.objects.all()

    for org in organizations:
        stats = OrganizationManager.get_organization_statistics(org)
        print(f"\n{org.name} ({org.code}):")
        print(f"  Total Users: {stats['user_count']}")
        print(f"  Active Users: {stats['active_users']}")
        print(f"  Roles: {stats['role_count']}")
        print(f"  Total Pools: {stats['pool_count']}")
        print(f"  Root Pools: {stats['root_pools']}")


def example_8_user_organizations():
    """Example 8: List user's organizations and roles"""
    print_section("Example 8: User Organizations and Roles")

    user = User.objects.get(username='admin')
    print(f"User: {user.username} ({user.email})")

    organizations = user.get_organizations()
    print(f"\nBelongs to {organizations.count()} organization(s):")

    for org in organizations:
        roles = user.get_roles_in_organization(org)
        print(f"\n  {org.name} ({org.code}):")
        for role in roles:
            print(f"    - {role.name} ({role.permissions.count()} permissions)")


def main():
    """Run all examples"""
    print("\n" + "=" * 60)
    print("  RBAC Organization Management System - Example Usage")
    print("=" * 60)

    try:
        # Check if data exists
        if not Organization.objects.exists():
            print("\n⚠ No data found in database.")
            print("Please run: python manage.py seed_data")
            return

        # Run examples
        example_2_permission_checking()
        example_3_hierarchical_pools()
        example_4_pool_inheritance()
        example_5_pool_queries()
        example_6_moving_pools()
        example_7_organization_statistics()
        example_8_user_organizations()

        print("\n" + "=" * 60)
        print("  All examples completed successfully!")
        print("=" * 60 + "\n")

    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == '__main__':
    main()
