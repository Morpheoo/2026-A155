from sqlalchemy import text

from .dialect import is_sqlite


def delete_own_admin_account(engine, user_id, username):
    """Elimina la cuenta autenticada y conserva sus registros de investigación."""
    with engine.begin() as conn:
        # Serializa las bajas y los cambios de rol/estado mientras se comprueba
        # que queda otro administrador con acceso.
        if is_sqlite(conn):
            conn.exec_driver_sql("BEGIN IMMEDIATE")
        else:
            conn.execute(text("LOCK TABLE users IN SHARE ROW EXCLUSIVE MODE"))

        identity = {"user_id": user_id, "username": username}
        account = conn.execute(
            text("""
                SELECT id FROM users
                WHERE id = :user_id AND username = :username
                  AND role = 'admin' AND is_active = TRUE AND is_verified = TRUE
            """),
            identity,
        ).scalar_one_or_none()
        if account is None:
            return False, "La sesión ya no corresponde a una cuenta de administrador activa."

        another_admin = conn.execute(
            text("""
                SELECT id FROM users
                WHERE id <> :user_id AND role = 'admin'
                  AND is_active = TRUE AND is_verified = TRUE
                LIMIT 1
            """),
            {"user_id": user_id},
        ).scalar_one_or_none()
        if another_admin is None:
            return False, "Debe quedar al menos otro administrador activo y verificado."

        conn.execute(text("UPDATE experiments SET created_by = NULL WHERE created_by = :user_id"), identity)
        conn.execute(text("UPDATE treatments SET created_by = NULL WHERE created_by = :user_id"), identity)
        conn.execute(text("DELETE FROM users WHERE id = :user_id AND username = :username"), identity)

    return True, "Tu cuenta fue eliminada. Ya puedes volver a registrar el correo."
