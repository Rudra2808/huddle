from django.db import migrations


def apply_rls_policies(apps, schema_editor):
    if schema_editor.connection.vendor != 'postgresql':
        return
    statements = [
        "ALTER TABLE ai_chat_chat ENABLE ROW LEVEL SECURITY;",
        (
            """
            CREATE POLICY "Users can view their own chats" ON ai_chat_chat
            FOR SELECT USING (auth.uid()::text = user_id::text);
            """
        ),
        (
            """
            CREATE POLICY "Users can manage their own chats" ON ai_chat_chat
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
        "DROP POLICY IF EXISTS \"Users can manage their own chats\" ON ai_chat_chat;",
        "DROP POLICY IF EXISTS \"Users can view their own chats\" ON ai_chat_chat;",
        "ALTER TABLE ai_chat_chat DISABLE ROW LEVEL SECURITY;",
    ]
    for sql in statements:
        schema_editor.execute(sql)

class Migration(migrations.Migration):
    
    dependencies = [
        ('ai_chat', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(apply_rls_policies, reverse_rls_policies),
    ]