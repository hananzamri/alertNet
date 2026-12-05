"""
Dashboard for AlertNet (Member 3).

Tkinter window of a receiving computer. It only DISPLAYS information:
  * application name, device ID, role, server connection status
  * active alerts with Acknowledge / Resolve buttons
  * alert history

It never talks to the network. client/receiver.py does that and calls:

    show_alert(alert)
    update_alert_status(alert_id, status, acknowledged_by=None)
    update_connection_status(status)
    show_history(alerts)

The alert dictionary is described in interface/alert_history.py.
"""

import tkinter as tk
from tkinter import ttk

from interface import notification

STATUS_COLORS = {
    "CONNECTED": "green",
    "DISCONNECTED": "red",
    "RECONNECTING": "orange"
}


def short_id(alert_id):
    """Server alert IDs are long UUIDs, so only the first 8 characters
    are shown in the tables."""
    return alert_id[:8]


def percent(value):
    return f"{float(value) * 100:.0f}%"


class Dashboard:

    def __init__(self, root, device_id, role, on_acknowledge, on_resolve):
        self.root = root
        self.on_acknowledge = on_acknowledge    # function(alert_id)
        self.on_resolve = on_resolve            # function(alert_id)

        root.title("AlertNet")
        root.geometry("850x600")

        # ---- title and device information ----
        tk.Label(
            root, text="ALERTNET", font=("Arial", 22, "bold")
        ).pack(pady=5)

        tk.Label(
            root,
            text=f"Device ID: {device_id}     Role: {role}",
            font=("Arial", 11)
        ).pack()

        self.status_label = tk.Label(
            root, text="Server Status: ...", font=("Arial", 11, "bold")
        )
        self.status_label.pack(pady=3)

        # ---- active alerts ----
        tk.Label(
            root, text="ACTIVE ALERTS", font=("Arial", 13, "bold")
        ).pack(pady=(10, 0))

        self.empty_label = tk.Label(root, text="No active alerts.", fg="gray")
        self.empty_label.pack()

        self.active_tree = self._make_table(
            ("id", "type", "source", "time", "confidence", "status", "ack"),
            ("Alert ID", "Alarm", "Source", "Time", "Confidence", "Status",
             "Acknowledged by")
        )
        self.active_tree.tag_configure("ACTIVE", background="#ffcccc")
        self.active_tree.tag_configure("ACKNOWLEDGED", background="#fff2b3")

        buttons = tk.Frame(root)
        buttons.pack(pady=5)

        tk.Button(
            buttons, text="Acknowledge", width=15,
            command=self._click_acknowledge
        ).pack(side="left", padx=5)

        tk.Button(
            buttons, text="Resolve", width=15,
            command=self._click_resolve
        ).pack(side="left", padx=5)

        # ---- alert history ----
        tk.Label(
            root, text="ALERT HISTORY", font=("Arial", 13, "bold")
        ).pack(pady=(10, 0))

        self.history_tree = self._make_table(
            ("id", "type", "source", "time", "ack", "resolved"),
            ("Alert ID", "Alarm", "Source", "Time", "Acknowledged",
             "Resolved")
        )

    def _make_table(self, columns, titles):
        table = ttk.Treeview(
            self.root, columns=columns, show="headings", height=6
        )

        for column, title in zip(columns, titles):
            table.heading(column, text=title)
            table.column(column, width=110, anchor="center")

        table.pack(fill="x", padx=10, pady=5)
        return table

    # ------------------------------------------------ used by receiver --
    def show_alert(self, alert):
        """Add an alert to the active table (popup + sound if ACTIVE)."""
        self.active_tree.insert(
            "", "end",
            iid=alert["alert_id"],
            tags=(alert["status"],),
            values=(
                short_id(alert["alert_id"]),
                alert["alarm_type"],
                alert["source_device"],
                alert["timestamp"],
                percent(alert["confidence"]),
                alert["status"],
                alert["acknowledged_by"] or "-"
            )
        )
        self._update_empty_label()

        if alert["status"] == "ACTIVE":
            notification.notify(self.root, alert)

    def update_alert_status(self, alert_id, status, acknowledged_by=None):
        """Change the status of a row. Resolved alerts leave the table."""
        if not self.active_tree.exists(alert_id):
            return

        if status == "RESOLVED":
            self.active_tree.delete(alert_id)
        else:
            self.active_tree.set(alert_id, "status", status)
            self.active_tree.item(alert_id, tags=(status,))

            if acknowledged_by:
                self.active_tree.set(alert_id, "ack", acknowledged_by)

        self._update_empty_label()

    def update_connection_status(self, status):
        """status: CONNECTED, DISCONNECTED or RECONNECTING."""
        self.status_label.config(
            text=f"Server Status: {status}",
            fg=STATUS_COLORS.get(status, "black")
        )

    def show_history(self, alerts):
        """Redraw the history table from a list of alerts."""
        self.history_tree.delete(*self.history_tree.get_children())

        for alert in alerts:
            if alert["acknowledged_by"]:
                acknowledged = f"Yes ({alert['acknowledged_by']})"
            elif alert["status"] == "ACKNOWLEDGED":
                acknowledged = "Yes"
            else:
                acknowledged = "No"

            resolved = "Yes" if alert["status"] == "RESOLVED" else "No"

            self.history_tree.insert(
                "", "end",
                values=(
                    short_id(alert["alert_id"]),
                    alert["alarm_type"],
                    alert["source_device"],
                    alert["timestamp"],
                    acknowledged,
                    resolved
                )
            )

    # ---------------------------------------------------------- helpers --
    def _update_empty_label(self):
        if self.active_tree.get_children():
            self.empty_label.config(text="")
        else:
            self.empty_label.config(text="No active alerts.")

    def _selected_alert_id(self):
        selected = self.active_tree.selection()
        if not selected:
            return None
        return selected[0]   # the row ID is the full alert ID

    def _click_acknowledge(self):
        alert_id = self._selected_alert_id()
        if alert_id:
            self.on_acknowledge(alert_id)

    def _click_resolve(self):
        alert_id = self._selected_alert_id()
        if alert_id:
            self.on_resolve(alert_id)
