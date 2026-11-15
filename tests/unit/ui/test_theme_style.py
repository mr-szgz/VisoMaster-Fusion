"""Exercise theme restoration in a real, isolated Qt application."""

import os
from pathlib import Path
import subprocess
import sys
import textwrap


def test_repeated_theme_restore_and_style_hints():
    script = textwrap.dedent('''
        import faulthandler
        from unittest.mock import patch
        from PySide6 import QtCore, QtWidgets
        from app.ui.core.proxy_style import ProxyStyle
        from app.ui import main_ui
        from app.ui.widgets.actions import control_actions

        faulthandler.enable()

        class Application(QtWidgets.QApplication):
            stylesheet_changes = 0

            def setStyleSheet(self, stylesheet):
                self.stylesheet_changes += 1
                super().setStyleSheet(stylesheet)

        app = Application([])
        style = ProxyStyle()
        app.setStyle(style)
        window = QtWidgets.QWidget()
        layout = QtWidgets.QVBoxLayout(window)
        slider = QtWidgets.QSlider(QtCore.Qt.Orientation.Horizontal)
        layout.addWidget(slider)
        layout.addWidget(QtWidgets.QComboBox())
        layout.addWidget(QtWidgets.QProgressBar())
        window.show()

        hint = QtWidgets.QStyle.StyleHint.SH_Slider_AbsoluteSetButtons
        assert style.styleHint(hint) == QtCore.Qt.MouseButton.LeftButton.value
        normal_hint = QtWidgets.QStyle.StyleHint.SH_Slider_PageSetButtons
        assert style.styleHint(normal_hint) == style.baseStyle().styleHint(normal_hint)

        with patch.object(control_actions.common_widget_actions,
                          'update_gpu_memory_progressbar'):
            for theme in ['True-Dark', 'Light'] * 10:
                previous_changes = app.stylesheet_changes
                control_actions.change_theme(window, theme)
                assert app.stylesheet_changes == previous_changes + 1
                stylesheet = app.styleSheet()
                for _ in range(10):
                    control_actions.change_theme(window, theme)
                    app.processEvents()
                assert app.stylesheet_changes == previous_changes + 1
                assert app.styleSheet() == stylesheet
                assert slider.style().styleHint(hint, None, slider) == 1

        window.close()
        print('20 theme changes and 200 unchanged restores passed')
    ''')
    result = subprocess.run(
        [sys.executable, '-c', script],
        cwd=Path(__file__).resolve().parents[3],
        env={**os.environ, 'QT_QPA_PLATFORM': 'offscreen'},
        capture_output=True,
        text=True,
        timeout=120,
    )
    assert result.returncode == 0, result.stdout + result.stderr
