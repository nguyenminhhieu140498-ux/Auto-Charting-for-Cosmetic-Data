"""High-DPI smooth chart preview widget with animated zoom, pan, and Fit-to-Frame mode."""
from __future__ import annotations

from io import BytesIO

from PySide6.QtCore import (
    QEasingCurve,
    QEvent,
    QPointF,
    QRectF,
    Qt,
    QVariantAnimation,
    Signal,
)
from PySide6.QtGui import QBrush, QColor, QImage, QPainter, QPixmap, QTransform
from PySide6.QtWidgets import (
    QFrame,
    QGraphicsOpacityEffect,
    QGraphicsPixmapItem,
    QGraphicsScene,
    QGraphicsView,
    QLabel,
    QVBoxLayout,
    QWidget,
)


def figure_to_pixmap(figure, dpi: int = 180) -> QPixmap:
    """Rasterize a Matplotlib Figure into a crisp high-DPI QPixmap."""
    buf = BytesIO()
    figure.savefig(buf, format="png", dpi=dpi, bbox_inches="tight", facecolor="#ffffff")
    data = buf.getvalue()
    image = QImage.fromData(data, "PNG")
    return QPixmap.fromImage(image)


class _SmoothPixmapItem(QGraphicsPixmapItem):
    """Pixmap item that uses high-quality Lanczos-like downsampling when zoomed out."""

    def __init__(self, pixmap: QPixmap):
        super().__init__(pixmap)
        self._source_image = pixmap.toImage()
        self._cached_scaled: QPixmap | None = None
        self._cached_key: tuple[int, int] = (0, 0)
        self.setTransformationMode(Qt.TransformationMode.SmoothTransformation)

    def paint(self, painter: QPainter, option, widget=None):
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        transform = painter.worldTransform()
        # Estimate on-screen scale factor (including Retina DPR)
        scale = max(abs(transform.m11()), abs(transform.m22()))
        if 0.05 < scale < 0.85:
            dpr = widget.devicePixelRatioF() if widget is not None else 1.0
            tw = max(1, int(round(self._source_image.width() * scale * dpr)))
            th = max(1, int(round(self._source_image.height() * scale * dpr)))
            key = (tw, th)
            if self._cached_key != key or self._cached_scaled is None:
                scaled_img = self._source_image.scaled(
                    tw, th,
                    Qt.AspectRatioMode.IgnoreAspectRatio,
                    Qt.TransformationMode.SmoothTransformation,
                )
                pix = QPixmap.fromImage(scaled_img)
                pix.setDevicePixelRatio(dpr)
                self._cached_scaled = pix
                self._cached_key = key
            painter.drawPixmap(self.boundingRect().toRect(), self._cached_scaled)
            return
        super().paint(painter, option, widget)


class ChartPreviewView(QGraphicsView):
    """Hardware-friendly QGraphicsView chart viewer with buttery zoom, pan & Fit-to-Frame."""

    zoomChanged = Signal(float, bool)  # (zoom_ratio, is_fit_mode)

    MIN_SCALE = 0.12
    MAX_SCALE = 6.0

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self._scene = QGraphicsScene(self)
        self.setScene(self._scene)
        self._pixmap_item: QGraphicsPixmapItem | None = None
        self._fit_mode: bool = True
        self._current_scale: float = 1.0
        self._target_scale: float = 1.0
        self._stretch_x: float = 1.0
        self._stretch_y: float = 1.0
        self._zoom_anchor_scene: QPointF | None = None
        self._zoom_anchor_view: QPointF | None = None

        self.setRenderHints(
            QPainter.RenderHint.Antialiasing
            | QPainter.RenderHint.SmoothPixmapTransform
            | QPainter.RenderHint.TextAntialiasing
        )
        self.setTransformationAnchor(QGraphicsView.ViewportAnchor.AnchorUnderMouse)
        self.setResizeAnchor(QGraphicsView.ViewportAnchor.AnchorViewCenter)
        self.setDragMode(QGraphicsView.DragMode.ScrollHandDrag)
        self.setFrameShape(QFrame.Shape.NoFrame)
        self.setBackgroundBrush(QBrush(QColor("#f8fafc")))
        self.setViewportUpdateMode(QGraphicsView.ViewportUpdateMode.SmartViewportUpdate)
        self.setOptimizationFlag(QGraphicsView.OptimizationFlag.DontAdjustForAntialiasing, True)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)

        # Smooth zoom animator
        self._zoom_anim = QVariantAnimation(self)
        self._zoom_anim.setDuration(130)
        self._zoom_anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._zoom_anim.valueChanged.connect(self._apply_animated_scale)

        # Subtle opacity fade-in when switching pages
        self._fade_effect: QGraphicsOpacityEffect | None = None
        self._fade_anim: QVariantAnimation | None = None

        # Empty-state overlay widget
        self._empty_overlay = QWidget(self.viewport())
        self._empty_overlay.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
        ov_layout = QVBoxLayout(self._empty_overlay)
        ov_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._empty_title = QLabel("No Chart Generated Yet")
        self._empty_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._empty_title.setStyleSheet("font-size: 16px; font-weight: 700; color: #334155;")
        self._empty_hint = QLabel("")
        self._empty_hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._empty_hint.setWordWrap(True)
        self._empty_hint.setStyleSheet("font-size: 12.5px; color: #64748b; line-height: 1.5; margin-top: 6px;")
        ov_layout.addWidget(self._empty_title)
        ov_layout.addWidget(self._empty_hint)
        self._empty_overlay.show()

    def set_empty_text(self, title: str, hint: str) -> None:
        self._empty_title.setText(title)
        self._empty_hint.setText(hint)

    @property
    def is_fit_mode(self) -> bool:
        return self._fit_mode

    @property
    def has_chart(self) -> bool:
        return self._pixmap_item is not None and not self._pixmap_item.pixmap().isNull()

    def clear_chart(self) -> None:
        self._zoom_anim.stop()
        self._scene.clear()
        self._pixmap_item = None
        self._current_scale = 1.0
        self._target_scale = 1.0
        self.resetTransform()
        self._empty_overlay.show()
        self._position_overlay()
        self.zoomChanged.emit(1.0, self._fit_mode)

    def set_pixmap(self, pixmap: QPixmap, *, animate: bool = True) -> None:
        self._zoom_anim.stop()
        self._stretch_x = 1.0
        self._stretch_y = 1.0
        self._scene.clear()
        self._pixmap_item = _SmoothPixmapItem(pixmap)
        self._scene.addItem(self._pixmap_item)
        rect = QRectF(pixmap.rect())
        # Give clean padding around the chart canvas
        margin = 20.0
        self._scene.setSceneRect(rect.adjusted(-margin, -margin, margin, margin))
        self._empty_overlay.hide()

        if self._fit_mode:
            self.fit_to_frame(animated=False)
        else:
            self._set_scale_immediate(self._current_scale)
            self.centerOn(self._pixmap_item)

        if animate:
            self._play_fade_in()

    def _play_fade_in(self) -> None:
        if self._pixmap_item is None:
            return
        effect = QGraphicsOpacityEffect()
        effect.setOpacity(0.18)
        self._pixmap_item.setGraphicsEffect(effect)
        self._fade_effect = effect
        anim = QVariantAnimation(self)
        anim.setDuration(150)
        anim.setStartValue(0.18)
        anim.setEndValue(1.0)
        anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        anim.valueChanged.connect(lambda v: effect.setOpacity(float(v)) if self._fade_effect is effect else None)
        anim.finished.connect(self._clear_fade_effect)
        self._fade_anim = anim
        anim.start()

    def _clear_fade_effect(self) -> None:
        if self._pixmap_item is not None and self._fade_effect is not None:
            self._pixmap_item.setGraphicsEffect(None)
        self._fade_effect = None

    def _compute_fit_scale(self) -> float:
        if not self.has_chart:
            return 1.0
        vp = self.viewport().rect()
        if vp.width() <= 20 or vp.height() <= 20:
            return 1.0
        pix = self._pixmap_item.pixmap()
        pw = max(1, pix.width())
        ph = max(1, pix.height())
        pad = 24
        scale_x = (vp.width() - pad) / pw
        scale_y = (vp.height() - pad) / ph
        return max(self.MIN_SCALE, min(self.MAX_SCALE, min(scale_x, scale_y)))

    def fit_to_frame(self, *, animated: bool = True) -> None:
        """Enable Fit-to-Frame mode and cleanly center the full chart inside viewport."""
        self._fit_mode = True
        if not self.has_chart:
            self.zoomChanged.emit(1.0, True)
            return
        target = self._compute_fit_scale()
        self._zoom_anchor_scene = None
        self._zoom_anchor_view = None
        if animated and abs(target - self._current_scale) > 0.005:
            self._animate_to_scale(target)
        else:
            self._set_scale_immediate(target)
        self.centerOn(self._pixmap_item)
        self.zoomChanged.emit(target, True)

    def set_fit_mode(self, enabled: bool) -> None:
        if enabled:
            self.fit_to_frame(animated=True)
        else:
            self._fit_mode = False
            self.zoomChanged.emit(self._current_scale, False)

    def zoom_actual_size(self) -> None:
        """Zoom smoothly to 100% (1:1 crisp visual scale, DPR-adjusted)."""
        if not self.has_chart:
            return
        self._fit_mode = False
        dpr = max(1.0, float(self.devicePixelRatioF()))
        # Rendered at 240 DPI (~2.5x 96dpi screen); 0.55x gives crisp 100% logical viewing scale
        logical_100 = min(1.0, 1.0 / max(1.0, dpr * 0.85))
        self._zoom_anchor_scene = None
        self._zoom_anchor_view = None
        self._animate_to_scale(logical_100)

    def zoom_by(self, factor: float, *, animated: bool = True, anchor_view_pos: QPointF | None = None) -> None:
        """Zoom smoothly by multiplicative factor (e.g., 1.25 to zoom in, 0.8 to zoom out)."""
        if not self.has_chart:
            return
        self._fit_mode = False
        base = self._target_scale if self._zoom_anim.state() == QVariantAnimation.State.Running else self._current_scale
        new_scale = max(self.MIN_SCALE, min(self.MAX_SCALE, base * factor))

        if anchor_view_pos is not None:
            self._zoom_anchor_view = QPointF(anchor_view_pos)
            self._zoom_anchor_scene = self.mapToScene(anchor_view_pos.toPoint())
        else:
            self._zoom_anchor_view = None
            self._zoom_anchor_scene = None

        if animated:
            self._animate_to_scale(new_scale)
        else:
            self._set_scale_immediate(new_scale)

    def _animate_to_scale(self, target_scale: float) -> None:
        self._target_scale = target_scale
        self._zoom_anim.stop()
        self._zoom_anim.setStartValue(self._current_scale)
        self._zoom_anim.setEndValue(target_scale)
        self._zoom_anim.start()

    def _apply_animated_scale(self, value) -> None:
        self._set_scale_immediate(float(value))

    def set_preview_stretch(self, sx: float, sy: float) -> None:
        """Apply instant non-uniform X/Y stretch while dragging sliders."""
        self._stretch_x = max(0.5, min(3.0, float(sx)))
        self._stretch_y = max(0.5, min(3.0, float(sy)))
        if self.has_chart:
            self._set_scale_immediate(self._current_scale)

    def _set_scale_immediate(self, scale: float) -> None:
        scale = max(self.MIN_SCALE, min(self.MAX_SCALE, scale))
        self._current_scale = scale
        self._target_scale = scale
        self.setTransform(QTransform.fromScale(scale * self._stretch_x, scale * self._stretch_y))
        if self._zoom_anchor_scene is not None and self._zoom_anchor_view is not None:
            new_view_pt = self.mapFromScene(self._zoom_anchor_scene)
            delta = new_view_pt - self._zoom_anchor_view.toPoint()
            self.horizontalScrollBar().setValue(self.horizontalScrollBar().value() + delta.x())
            self.verticalScrollBar().setValue(self.verticalScrollBar().value() + delta.y())
        elif self._fit_mode and self._pixmap_item is not None:
            self.centerOn(self._pixmap_item)
        self.zoomChanged.emit(self._current_scale, self._fit_mode)

    def _position_overlay(self) -> None:
        self._empty_overlay.setGeometry(self.viewport().rect())

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        self._position_overlay()
        if self._fit_mode and self.has_chart:
            self.fit_to_frame(animated=False)

    def wheelEvent(self, event) -> None:
        if not self.has_chart:
            super().wheelEvent(event)
            return
        # Smooth wheel zoom toward mouse cursor (works with both mouse wheel and trackpad scroll)
        pixel_delta = event.pixelDelta().y()
        angle_delta = event.angleDelta().y()
        if angle_delta:
            steps = angle_delta / 120.0
            factor = 1.18 ** steps
            self.zoom_by(factor, animated=True, anchor_view_pos=event.position())
            event.accept()
            return
        if pixel_delta:
            factor = 1.003 ** pixel_delta
            self.zoom_by(factor, animated=False, anchor_view_pos=event.position())
            event.accept()
            return
        super().wheelEvent(event)

    def mouseDoubleClickEvent(self, event) -> None:
        if not self.has_chart:
            super().mouseDoubleClickEvent(event)
            return
        if self._fit_mode:
            self.zoom_by(1.65, animated=True, anchor_view_pos=event.position())
        else:
            self.fit_to_frame(animated=True)
        event.accept()

    def viewportEvent(self, event) -> bool:
        if event.type() == QEvent.Type.NativeGesture and self.has_chart:
            if event.gestureType() == Qt.NativeGestureType.ZoomNativeGesture:
                val = float(event.value())
                if val:
                    factor = max(0.5, min(2.0, 1.0 + val))
                    self.zoom_by(factor, animated=False, anchor_view_pos=event.position())
                    return True
        return super().viewportEvent(event)
