from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QDialog,
    QHeaderView,
    QLabel,
    QGroupBox,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QSplitter,
    QTableWidgetItem,
    QTableWidget,
    QTableWidgetItem,
    QTabWidget,
    QDialogButtonBox,
    QInputDialog, 
    QMessageBox,
    QWidget
)

from PySide6.QtCore import Qt, QEvent
from PySide6.QtGui import QPixmap

from ui.icons import set_action_icon
from ui.break_and_shake_dialog import BreakAndShakeDialog
from ui.spawn_to_bulk_dialog import SpawnToBulkDialog
from ui.fruiting_dialog import FruitingDialog
from ui.harvest_dialog import HarvestDialog
from ui.drying_dialog import DryingDialog
from ui.event_details import EventDetailsDialog
from ui.photo_viewer import PhotoViewerDialog
from ui.edit_event_dialog import EditEventDialog

from event_repository import (
    add_break_and_shake,
    add_spawn_to_bulk,
    add_fruiting_conditions,
    add_harvest,
    add_drying,
    delete_event,
    get_events,
    get_event,
    update_event,
    update_event_measurement,
    update_event_details as save_event_details
)

from cultivation_repository import (
    get_jars,
    get_boxes,
    add_jar,
    add_box,
    remove_jar,
    remove_box
)

from photo_repository import (
    get_photos,
    get_photos_directory,
    get_project_photos,
    delete_event_photos,
)


class ProjectDetailsDialog(QDialog):
    """Display the cultivation units associated with a project."""

    def load_cultivation_units(self) -> None:
        """Load this project's jars and boxes from SQLite"""

        jars = get_jars(self.project_id)
        boxes = get_boxes(self.project_id)

        self.jars_table.setRowCount(len(jars))

        for row, (jar_id, jar_number) in enumerate(jars):
            item = QTableWidgetItem(str(jar_number))

            # Keep the database ID separate from the displayed jar number.
            item.setData(Qt.ItemDataRole.UserRole, jar_id)

            self.jars_table.setItem(row, 0, item)

        self.boxes_table.setRowCount(len(boxes))

        for row, (box_id, box_number, description) in enumerate(boxes):
            number_item = QTableWidgetItem(str(box_number))

            # Store the internal box ID for reliable deletion.
            number_item.setData(Qt.ItemDataRole.UserRole, box_id)

            self.boxes_table.setItem(row, 0, number_item)
            self.boxes_table.setItem(
                row,
                1,
                QTableWidgetItem(description or "")
            )

        self.jars_table.resizeColumnsToContents()
        self.boxes_table.resizeColumnsToContents()

    def load_events(self) -> None:
        """Populate the event timeline from SQLite, newest first."""

        events = get_events(self.project_id)

        self.events_table.setRowCount(len(events))

        for row, event in enumerate(events):
            (
                event_id,
                event_date,
                event_type,
                jar_number,
                box_number,
                details,
                notes,
            ) = event

            values = (
                event_date,
                event_type.replace("_", " ").title(),
                str(jar_number) if jar_number is not None else "",
                str(box_number) if box_number is not None else "",
                details or "",
            )

            for column, value in enumerate(values):
                item = QTableWidgetItem(value)

                if column == 0:
                    # Preserve the database ID independently of the displayed date.
                    item.setData(Qt.ItemDataRole.UserRole, event_id)

                self.events_table.setItem(row, column, item)


    def update_remove_buttons(self) -> None:
        """Enable removal buttons only when a row is selected."""

        self.remove_jar_button.setEnabled(
            bool(self.jars_table.selectedItems())
        )

        self.remove_box_button.setEnabled(
            bool(self.boxes_table.selectedItems())
        )


    def __init__(self, project_id: int, project_name: str, parent=None):
        super().__init__(parent)

        self.project_id = project_id

        self.setWindowTitle(f"MycoHelper - {project_name}")
        self.resize(1000, 700)

        layout = QVBoxLayout(self)
        self.tabs = QTabWidget()
        layout.addWidget(self.tabs)

        overview_tab = QWidget()
        overview_layout = QVBoxLayout(overview_tab)
        overview_layout.setSpacing(10)

        self.tabs.addTab(overview_tab, "Overview")

        events_tab = QWidget()
        events_layout = QVBoxLayout(events_tab)
        events_layout.setSpacing(10)

        self.events_table = QTableWidget(0, 5)
        # Hide row numbers because they are display positions, not event IDs.
        self.events_table.verticalHeader().setVisible(False)


        self.events_table.setHorizontalHeaderLabels(
            ["Date", "Event", "Jar", "Box", "Details"]
        )

        header = self.events_table.horizontalHeader()

        header.setSectionResizeMode(
            QHeaderView.ResizeMode.Interactive
        )

        # Give the Details column the remaining available width.
        header.setSectionResizeMode(
            4,
            QHeaderView.ResizeMode.Stretch
        )

        self.events_table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )

        self.events_table.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows
        )

        self.events_table.cellDoubleClicked.connect(
            self.open_event_details
        )

        # Allow the user to resize the timeline and event details independently.
        self.events_splitter = QSplitter(Qt.Orientation.Vertical)

        self.events_splitter.addWidget(self.events_table)

       # Display the selected event's notes and photographs below the timeline.
        details_group = QGroupBox("Selected Event")
        details_layout = QVBoxLayout(details_group)

        self.event_summary = QLabel("Select an event to view its details.")
        details_layout.addWidget(self.event_summary)

        self.event_notes = QLabel("")
        self.event_notes.setWordWrap(True)
        details_layout.addWidget(self.event_notes)

        self.photo_scroll = QScrollArea()
        self.photo_scroll.setWidgetResizable(True)
        self.photo_scroll.setMinimumHeight(130)

        self.photo_container = QWidget()
        self.photo_layout = QHBoxLayout(self.photo_container)

        self.photo_scroll.setWidget(self.photo_container)
        details_layout.addWidget(self.photo_scroll)

        self.events_splitter.addWidget(details_group)

        self.events_splitter.setStretchFactor(0, 3)
        self.events_splitter.setStretchFactor(1, 2)

        events_layout.addWidget(self.events_splitter)

        self.events_table.itemSelectionChanged.connect(
            self.update_event_details
        )

        # Keep event actions together in a compact, horizontally scrollable row.
        toolbar_scroll = QScrollArea()
        toolbar_scroll.setWidgetResizable(False)
        toolbar_scroll.setFrameShape(QScrollArea.Shape.NoFrame)
        toolbar_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        toolbar_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        toolbar_container = QWidget()
        event_toolbar = QHBoxLayout(toolbar_container)
        event_toolbar.setContentsMargins(0, 0, 0, 0)
        event_toolbar.setSpacing(6)

        self.add_break_and_shake_button = QPushButton("Add Break && Shake")

        event_toolbar.addWidget(self.add_break_and_shake_button)

        self.add_break_and_shake_button.clicked.connect(
            self.create_break_and_shake
        )
        self.add_spawn_to_bulk_button = QPushButton("Add Spawn to Bulk")
        event_toolbar.addWidget(self.add_spawn_to_bulk_button)

        self.add_spawn_to_bulk_button.clicked.connect(
            self.create_spawn_to_bulk
        )
        self.add_fruiting_button = QPushButton("Start Fruiting")

        event_toolbar.addWidget(self.add_fruiting_button)

        self.add_fruiting_button.clicked.connect(
            self.create_fruiting_conditions
        )

        self.add_harvest_button = QPushButton("Record Harvest")

        event_toolbar.addWidget(self.add_harvest_button)

        self.add_harvest_button.clicked.connect(
            self.create_harvest
        )

        self.add_drying_button = QPushButton("Record Drying")

        event_toolbar.addWidget(self.add_drying_button)

        self.add_drying_button.clicked.connect(
            self.create_drying
        )

        self.delete_event_button = QPushButton("Delete Event")
        self.delete_event_button.setEnabled(False)

        event_toolbar.addWidget(self.delete_event_button)

        self.delete_event_button.clicked.connect(
            self.delete_selected_event
        )

        self.edit_event_button = QPushButton("Edit Event")
        self.edit_event_button.setEnabled(False)

        event_toolbar.addWidget(self.edit_event_button)

        self.edit_event_button.clicked.connect(
            self.edit_selected_event
        )

        event_toolbar.addStretch()
        for button in (
            self.add_break_and_shake_button,
            self.add_spawn_to_bulk_button,
            self.add_fruiting_button,
            self.add_harvest_button,
            self.add_drying_button,
            self.edit_event_button,
            self.delete_event_button,
        ):
            button.setMinimumHeight(32)

            button.setSizePolicy(
                QSizePolicy.Policy.Fixed,
                QSizePolicy.Policy.Fixed,
            )

        toolbar_container.adjustSize()
        toolbar_scroll.setWidget(toolbar_container)
        toolbar_scroll.setFixedHeight(toolbar_container.sizeHint().height() + 22)
        events_layout.addWidget(toolbar_scroll)

        self.events_table.itemSelectionChanged.connect(
            self.update_delete_event_button
        )

        self.tabs.addTab(events_tab, "Events")

        heading = QLabel(f"Project: {project_name}")
        overview_layout.addWidget(heading)

        # Jars and boxes are separate because they represent
        # different stages of the cultivation lifecycle.
        jars_group = QGroupBox("Grain Jars")
        jars_layout = QVBoxLayout(jars_group)

        self.jars_table = QTableWidget(0, 1)
        self.jars_table.verticalHeader().setVisible(False)

        self.jars_table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )
        self.jars_table.setHorizontalHeaderLabels(["Jar Number"])

        self.jars_table.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows
        )
        self.jars_table.setSelectionMode(
            QTableWidget.SelectionMode.SingleSelection
        )

        jars_layout.addWidget(self.jars_table)
        jar_actions = QHBoxLayout()
        jar_actions.setSpacing(8)
        self.add_jar_button = QPushButton("Add Jar")
        jar_actions.addWidget(self.add_jar_button)

        self.add_jar_button.clicked.connect(self.create_jar)
        self.remove_jar_button = QPushButton("Remove Jar")
        self.remove_jar_button.setEnabled(False)

        jar_actions.addWidget(self.remove_jar_button)
        jar_actions.addStretch()
        jars_layout.addLayout(jar_actions)

        self.remove_jar_button.clicked.connect(self.delete_jar)

        overview_layout.addWidget(jars_group)

        boxes_group = QGroupBox("Fruiting Boxes")
        boxes_layout = QVBoxLayout(boxes_group)

        self.boxes_table = QTableWidget(0, 2)
        self.boxes_table.verticalHeader().setVisible(False)
        self.boxes_table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )
        self.boxes_table.setHorizontalHeaderLabels(
            ["Box Number", "Description"]
        )

        self.boxes_table.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows
        )
        self.boxes_table.setSelectionMode(
            QTableWidget.SelectionMode.SingleSelection
        )

        boxes_layout.addWidget(self.boxes_table)
        box_actions = QHBoxLayout()
        box_actions.setSpacing(8)
        self.add_box_button = QPushButton("Add Box")
        box_actions.addWidget(self.add_box_button)

        self.add_box_button.clicked.connect(self.create_box)

        self.remove_box_button = QPushButton("Remove Box")
        self.remove_box_button.setEnabled(False)

        box_actions.addWidget(self.remove_box_button)
        box_actions.addStretch()
        boxes_layout.addLayout(box_actions)

        self.jars_table.itemSelectionChanged.connect(
            self.update_remove_buttons
        )

        self.boxes_table.itemSelectionChanged.connect(
            self.update_remove_buttons
        )

        self.remove_box_button.clicked.connect(self.delete_box)

        overview_layout.addWidget(boxes_group)

        # Show recent cultivation photographs without opening individual events.
        photos_group = QGroupBox("Recent Project Photographs")
        photos_layout = QVBoxLayout(photos_group)

        self.project_photo_scroll = QScrollArea()
        self.project_photo_scroll.setWidgetResizable(True)
        self.project_photo_scroll.setMinimumHeight(180)

        self.project_photo_container = QWidget()
        self.project_photo_layout = QHBoxLayout(self.project_photo_container)

        self.project_photo_scroll.setWidget(self.project_photo_container)
        photos_layout.addWidget(self.project_photo_scroll)

        overview_layout.addWidget(photos_group)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Close
        )

        buttons.rejected.connect(self.reject)

        layout.addWidget(buttons)

        set_action_icon(self.add_break_and_shake_button, "add")
        set_action_icon(self.add_spawn_to_bulk_button, "add")
        set_action_icon(self.add_fruiting_button, "add")
        set_action_icon(self.add_harvest_button, "add")
        set_action_icon(self.add_drying_button, "add")

        set_action_icon(self.edit_event_button, "edit")
        set_action_icon(self.delete_event_button, "delete")

        set_action_icon(self.add_jar_button, "add")
        set_action_icon(self.remove_jar_button, "delete")

        set_action_icon(self.add_box_button, "add")
        set_action_icon(self.remove_box_button, "delete")

        # Recalculate the toolbar after adding button icons.
        event_toolbar.activate()
        toolbar_container.setMinimumSize(event_toolbar.sizeHint())
        toolbar_container.adjustSize()

        self.load_cultivation_units()
        self.load_events()
        self.load_project_photos()

    
    def create_jar(self) -> None:
        """Create the next numbered jar for this project."""
        try:
            jar_number = add_jar(self.project_id)

        except Exception as error:
            QMessageBox.critical(
                self,
                "Unable to Add Jar",
                f"Could not create the jar:\n{error}",
            )
            return

        self.load_cultivation_units()

    def delete_jar(self) -> None:
        """Remove the selected jar after confirmation."""

        row = self.jars_table.currentRow()

        if row < 0:
            return

        item = self.jars_table.item(row, 0)

        if item is None:
            return

        jar_id = item.data(Qt.ItemDataRole.UserRole)
        jar_number = item.text()

        confirmation = QMessageBox.question(
            self,
            "Remove Jar",
            f"Remove Jar {jar_number} from this project?",
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )

        if confirmation != QMessageBox.StandardButton.Yes:
            return

        try:
            removed = remove_jar(jar_id)

        except (ValueError, Exception) as error:
            QMessageBox.warning(
                self,
                "Unable to Remove Jar",
                str(error),
            )
            return

        if not removed:
            QMessageBox.information(
                self,
                "Jar Not Found",
                "The selected jar no longer exists.",
            )

        self.load_cultivation_units()


    def create_box(self) -> None:
        """Create a numbered fruiting box with an optional description."""

        description, accepted = QInputDialog.getText(
            self,
            "Add Fruiting Box",
            "Description (optional):",
        )

        if not accepted:
            return

        try:
            box_number = add_box(
                self.project_id,
                description.strip() or None,
            )

        except Exception as error:
            QMessageBox.critical(
                self,
                "Unable to Add Box",
                f"Could not create the box:\n{error}",
            )
            return

        self.load_cultivation_units()

    def delete_box(self) -> None:
        """Remove the selected box after confirmation."""

        row = self.boxes_table.currentRow()

        if row < 0:
            return

        item = self.boxes_table.item(row, 0)

        if item is None:
            return

        box_id = item.data(Qt.ItemDataRole.UserRole)
        box_number = item.text()

        confirmation = QMessageBox.question(
            self,
            "Remove Box",
            f"Remove Box {box_number} from this project?",
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )

        if confirmation != QMessageBox.StandardButton.Yes:
            return

        try:
            removed = remove_box(box_id)

        except (ValueError, Exception) as error:
            QMessageBox.warning(
                self,
                "Unable to Remove Box",
                str(error),
            )
            return

        if not removed:
            QMessageBox.information(
                self,
                "Box Not Found",
                "The selected box no longer exists.",
            )

        self.load_cultivation_units()


    def create_break_and_shake(self) -> None:
        """Open the event dialog and save the event to SQLite."""

        dialog = BreakAndShakeDialog(self.project_id, self)

        if dialog.exec() != QDialog.DialogCode.Accepted:
            return

        data = dialog.get_data()

        try:
            add_break_and_shake(
                project_id=self.project_id,
                jar_id=data["jar_id"],
                event_date=data["event_date"],
                notes=data["notes"],
            )

        except Exception as error:
            QMessageBox.critical(
                self,
                "Unable to Save Event",
                f"Could not record the break-and-shake event:\n{error}",
            )
            return

        self.load_events()


    def create_spawn_to_bulk(self) -> None:
        """Open the transfer dialog and save its event to SQLite."""

        dialog = SpawnToBulkDialog(self.project_id, self)

        if dialog.exec() != QDialog.DialogCode.Accepted:
            return

        data = dialog.get_data()

        try:
            add_spawn_to_bulk(
                project_id=self.project_id,
                jar_id=data["jar_id"],
                box_id=data["box_id"],
                event_date=data["event_date"],
                notes=data["notes"],
            )

        except Exception as error:
            QMessageBox.critical(
                self,
                "Unable to Save Event",
                f"Could not record the spawn-to-bulk event:\n{error}",
            )
            return

        self.load_events()


    def create_fruiting_conditions(self) -> None:
        """Record the initial fruiting conditions for a box."""

        dialog = FruitingDialog(self.project_id, self)

        if dialog.exec() != QDialog.DialogCode.Accepted:
            return

        data = dialog.get_data()

        try:
            add_fruiting_conditions(
                project_id=self.project_id,
                box_id=data["box_id"],
                event_date=data["event_date"],
                temperature=data["temperature"],
                notes=data["notes"],
            )

        except Exception as error:
            QMessageBox.critical(
                self,
                "Unable to Save Event",
                f"Could not start fruiting conditions:\n{error}",
            )
            return

        self.load_events()


    def create_harvest(self) -> None:
        """Record a harvest and refresh the event timeline."""

        dialog = HarvestDialog(self.project_id, self)

        if dialog.exec() != QDialog.DialogCode.Accepted:
            return

        data = dialog.get_data()

        try:
            add_harvest(
                project_id=self.project_id,
                box_id=data["box_id"],
                event_date=data["event_date"],
                fresh_weight=data["fresh_weight"],
                notes=data["notes"],
            )

        except Exception as error:
            QMessageBox.critical(
                self,
                "Unable to Save Event",
                f"Could not record the harvest:\n{error}",
            )
            return

        self.load_events()


    def create_drying(self) -> None:
        """Record a drying session involving one or more harvests."""

        dialog = DryingDialog(self.project_id, self)

        if dialog.exec() != QDialog.DialogCode.Accepted:
            return

        data = dialog.get_data()

        try:
            add_drying(
                project_id=self.project_id,
                harvest_ids=data["harvest_ids"],
                event_date=data["event_date"],
                dry_weight=data["dry_weight"],
                notes=data["notes"],
            )

        except Exception as error:
            QMessageBox.critical(
                self,
                "Unable to Save Event",
                f"Could not record the drying session:\n{error}",
            )
            return

        self.load_events()


    def open_event_details(self, row: int, column: int) -> None:
        """Open the photographs dialog for the selected event."""
        item = self.events_table.item(row, 0)

        if item is None:
            return

        event_id = item.data(Qt.ItemDataRole.UserRole)

        dialog = EventDetailsDialog(event_id, self)
        dialog.exec()

        # Photos may have been added while the dialog was open.
        self.update_event_details()
        self.load_project_photos()


    def update_delete_event_button(self) -> None:
        """Enable event actions only when an event is selected."""

        selected = bool(self.events_table.selectedItems())

        self.delete_event_button.setEnabled(selected)
        self.edit_event_button.setEnabled(selected)


    def delete_selected_event(self) -> None:
        """Delete the selected event after confirmation."""

        row = self.events_table.currentRow()

        if row < 0:
            return

        item = self.events_table.item(row, 0)

        if item is None:
            return

        event_id = item.data(Qt.ItemDataRole.UserRole)

        event_date = item.text()
        event_type = self.events_table.item(row, 1).text()

        confirmation = QMessageBox.question(
            self,
            "Delete Event",
            (
                f"Delete this {event_type} event from {event_date}?\n\n"
                "Associated photographs will also be deleted.\n"
                "This action cannot be undone."
            ),
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )

        if confirmation != QMessageBox.StandardButton.Yes:
            return

        try:
            deleted = delete_event(event_id)

        except Exception as error:
            QMessageBox.warning(
                self,
                "Unable to Delete Event",
                str(error),
            )
            return

        if not deleted:
            QMessageBox.information(
                self,
                "Event Not Found",
                "The selected event no longer exists.",
            )
            self.load_events()
            return

        try:
            delete_event_photos(event_id)

        except Exception as error:
            QMessageBox.warning(
                self,
                "Photograph Cleanup Failed",
                (
                    "The event was deleted from the database, but "
                    f"its photograph files could not be removed:\n{error}"
                ),
            )

        self.load_events()

        # Clear the previous selection after refreshing the event list.
        self.events_table.clearSelection()
        self.events_table.setCurrentCell(-1, -1)
        self.update_delete_event_button()


    def update_event_details(self) -> None:
        """Display the selected event's notes and photograph thumbnails."""

        row = self.events_table.currentRow()

        if row < 0:
            self.event_summary.setText("Select an event to view its details.")
            self.event_notes.clear()
            self.clear_photo_thumbnails()
            return

        item = self.events_table.item(row, 0)

        if item is None:
            return

        event_id = item.data(Qt.ItemDataRole.UserRole)

        event_date = self.events_table.item(row, 0).text()
        event_type = self.events_table.item(row, 1).text()

        self.event_summary.setText(f"{event_type} - {event_date}")

        # The event query already includes notes, so reuse those values.
        events = get_events(self.project_id)

        for event in events:
            if event[0] == event_id:
                notes = event[6] or "No notes recorded."
                self.event_notes.setText(notes)
                break

        self.load_photo_thumbnails(event_id)

    def clear_photo_thumbnails(self) -> None:
        """Remove thumbnails belonging to the previously selected event."""

        while self.photo_layout.count():
            item = self.photo_layout.takeAt(0)

            if item.widget():
                item.widget().deleteLater()


    def load_photo_thumbnails(self, event_id: int) -> None:
        """Display scaled thumbnails for the selected event."""

        self.clear_photo_thumbnails()

        photos_dir = get_photos_directory()

        for photo_id, file_path, caption in get_photos(event_id):
            image_path = photos_dir / file_path

            if not image_path.exists():
                continue

            pixmap = QPixmap(str(image_path))

            if pixmap.isNull():
                continue

            thumbnail = QLabel()

            thumbnail.setPixmap(
                pixmap.scaled(
                    120,
                    120,
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation,
                )
            )

            thumbnail.setToolTip(caption or image_path.name)

            # Associate the full-resolution image with this thumbnail.
            thumbnail.image_path = image_path
            thumbnail.caption = caption

            thumbnail.setCursor(
                Qt.CursorShape.PointingHandCursor
            )

            thumbnail.installEventFilter(self)

            self.photo_layout.addWidget(thumbnail)

        self.photo_layout.addStretch()

    def eventFilter(self, watched, event) -> bool:
        """Open the photograph viewer when a thumbnail is clicked."""

        if (
            event.type() == QEvent.Type.MouseButtonRelease
            and hasattr(watched, "image_path")
        ):
            viewer = PhotoViewerDialog(
                watched.image_path,
                watched.caption,
                self,
            )

            viewer.exec()

            return True

        return super().eventFilter(watched, event)


    def load_project_photos(self) -> None:
        """Display recent photographs associated with this project."""

        # Remove previously displayed thumbnails.
        while self.project_photo_layout.count():
            item = self.project_photo_layout.takeAt(0)

            if item.widget():
                item.widget().deleteLater()

        photos_dir = get_photos_directory()

        for photo_id, file_path, caption, event_date, event_type in get_project_photos(
            self.project_id
        ):
            image_path = photos_dir / file_path

            if not image_path.exists():
                continue

            pixmap = QPixmap(str(image_path))

            if pixmap.isNull():
                continue

            thumbnail = QLabel()

            thumbnail.setPixmap(
                pixmap.scaled(
                    150,
                    150,
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation,
                )
            )

            thumbnail.setToolTip(
                f"{event_type.replace('_', ' ').title()} - {event_date}"
            )

            # Reuse the existing event filter and full-size viewer.
            thumbnail.image_path = image_path
            thumbnail.caption = caption

            thumbnail.setCursor(Qt.CursorShape.PointingHandCursor)
            thumbnail.installEventFilter(self)

            self.project_photo_layout.addWidget(thumbnail)

        self.project_photo_layout.addStretch()


    def edit_selected_event(self) -> None:
        """Edit the selected event's date and notes."""

        row = self.events_table.currentRow()

        if row < 0:
            return

        item = self.events_table.item(row, 0)

        if item is None:
            return

        event_id = item.data(Qt.ItemDataRole.UserRole)

        event_data = get_event(event_id)

        if event_data is None:
            QMessageBox.warning(
                self,
                "Event Not Found",
                "The selected event no longer exists.",
            )
            self.load_events()
            return

        dialog = EditEventDialog(event_data, self)

        if dialog.exec() != QDialog.DialogCode.Accepted:
            return

        data = dialog.get_data()

        try:
            updated = save_event_details(
                event_id=event_id,
                event_date=data["event_date"],
                notes=data["notes"],
                measurement=data.get("measurement"),
                jar_id=data.get("jar_id"),
                box_id=data.get("box_id"),
            )

        except Exception as error:
            QMessageBox.critical(
                self,
                "Unable to Update Event",
                f"Could not update the event:\n{error}",
            )
            return

        if not updated:
            QMessageBox.warning(
                self,
                "Event Not Found",
                "The event no longer exists.",
            )

        self.load_events()
        self.update_event_details()
