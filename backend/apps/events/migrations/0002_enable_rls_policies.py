from django.db import migrations


def apply_rls_policies(apps, schema_editor):
    if schema_editor.connection.vendor != 'postgresql':
        return
    statements = [
        "ALTER TABLE events ENABLE ROW LEVEL SECURITY;",
        "ALTER TABLE event_attendees ENABLE ROW LEVEL SECURITY;",
        (
            """
            CREATE POLICY "Authenticated users can view events" ON events
            FOR SELECT USING (auth.role() = 'authenticated');
            """
        ),
        (
            """
            CREATE POLICY "Hosts can manage their events" ON events
            FOR ALL USING (auth.uid()::text = host_id::text);
            """
        ),
        (
            """
            CREATE POLICY "Users can view event attendees" ON event_attendees
            FOR SELECT USING (
                auth.uid()::text = user_id::text OR 
                EXISTS(SELECT 1 FROM events WHERE events.id = event_attendees.event_id AND events.host_id::text = auth.uid()::text)
            );
            """
        ),
        (
            """
            CREATE POLICY "Users can manage their own attendance" ON event_attendees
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
        "DROP POLICY IF EXISTS \"Users can manage their own attendance\" ON event_attendees;",
        "DROP POLICY IF EXISTS \"Users can view event attendees\" ON event_attendees;",
        "DROP POLICY IF EXISTS \"Hosts can manage their events\" ON events;",
        "DROP POLICY IF EXISTS \"Authenticated users can view events\" ON events;",
        "ALTER TABLE event_attendees DISABLE ROW LEVEL SECURITY;",
        "ALTER TABLE events DISABLE ROW LEVEL SECURITY;",
    ]
    for sql in statements:
        schema_editor.execute(sql)

class Migration(migrations.Migration):
    
    dependencies = [
        ('events', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(apply_rls_policies, reverse_rls_policies),
    ]