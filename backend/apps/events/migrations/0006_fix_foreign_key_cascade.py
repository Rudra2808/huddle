# Generated migration to fix foreign key cascade behavior

from django.db import migrations


def apply_fk_cascade_fix(apps, schema_editor):
    if schema_editor.connection.vendor != 'postgresql':
        return
    schema_editor.execute(
        """
        -- Drop the existing foreign key constraint
        ALTER TABLE event_attendees 
        DROP CONSTRAINT IF EXISTS event_attendees_event_id_8c4f0b6b_fk_events_id;
        
        -- Recreate the foreign key constraint with CASCADE delete
        ALTER TABLE event_attendees 
        ADD CONSTRAINT event_attendees_event_id_8c4f0b6b_fk_events_id 
        FOREIGN KEY (event_id) REFERENCES events(id) ON DELETE CASCADE;
        """
    )


def reverse_fk_cascade_fix(apps, schema_editor):
    if schema_editor.connection.vendor != 'postgresql':
        return
    schema_editor.execute(
        """
        -- Reverse: Drop CASCADE and recreate without CASCADE (original behavior)
        ALTER TABLE event_attendees 
        DROP CONSTRAINT IF EXISTS event_attendees_event_id_8c4f0b6b_fk_events_id;
        
        ALTER TABLE event_attendees 
        ADD CONSTRAINT event_attendees_event_id_8c4f0b6b_fk_events_id 
        FOREIGN KEY (event_id) REFERENCES events(id);
        """
    )


class Migration(migrations.Migration):

    dependencies = [
        ('events', '0005_merge_20250618_1725'),
    ]

    operations = [
        migrations.RunPython(apply_fk_cascade_fix, reverse_fk_cascade_fix),
    ]