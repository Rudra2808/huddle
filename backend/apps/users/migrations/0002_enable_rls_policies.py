from django.db import migrations


def apply_rls_policies(apps, schema_editor):
    if schema_editor.connection.vendor != 'postgresql':
        return
    statements = [
        "ALTER TABLE users ENABLE ROW LEVEL SECURITY;",
        "ALTER TABLE user_preferences ENABLE ROW LEVEL SECURITY;",
        "ALTER TABLE friendships ENABLE ROW LEVEL SECURITY;",
        (
            """
            CREATE POLICY "Users can view their own profile" ON users
            FOR SELECT USING (auth.uid()::text = id::text);
            """
        ),
        (
            """
            CREATE POLICY "Users can update their own profile" ON users
            FOR UPDATE USING (auth.uid()::text = id::text);
            """
        ),
        (
            """
            CREATE POLICY "Users can manage their own preferences" ON user_preferences
            FOR ALL USING (auth.uid()::text = user_id::text);
            """
        ),
        (
            """
            CREATE POLICY "Users can view their friendships" ON friendships
            FOR SELECT USING (auth.uid()::text = user_id::text OR auth.uid()::text = friend_id::text);
            """
        ),
        (
            """
            CREATE POLICY "Users can manage their own friendships" ON friendships
            FOR ALL USING (auth.uid()::text = user_id::text);
            """
        ),
    ]
    for sql in statements:
        schema_editor.execute(sql)


def reverse_rls_policies(apps, schema_editor):
    if schema_editor.connection.vendor != 'postgresql':
        return
    statements = [
        "DROP POLICY IF EXISTS \"Users can manage their own friendships\" ON friendships;",
        "DROP POLICY IF EXISTS \"Users can view their friendships\" ON friendships;",
        "DROP POLICY IF EXISTS \"Users can manage their own preferences\" ON user_preferences;",
        "DROP POLICY IF EXISTS \"Users can update their own profile\" ON users;",
        "DROP POLICY IF EXISTS \"Users can view their own profile\" ON users;",
        "ALTER TABLE friendships DISABLE ROW LEVEL SECURITY;",
        "ALTER TABLE user_preferences DISABLE ROW LEVEL SECURITY;",
        "ALTER TABLE users DISABLE ROW LEVEL SECURITY;",
    ]
    for sql in statements:
        schema_editor.execute(sql)

class Migration(migrations.Migration):
    
    dependencies = [
        ('users', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(apply_rls_policies, reverse_rls_policies),
    ]