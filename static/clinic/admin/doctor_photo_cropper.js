/**
 * Обрезка фото врача в Django admin (поле photo) перед отправкой формы.
 * Требуется Cropper.js (глобал Cropper).
 */
(function () {
    var CROP_SIZE = 400;
    var JPEG_QUALITY = 0.92;

    function ready(fn) {
        if (document.readyState !== 'loading') {
            fn();
        } else {
            document.addEventListener('DOMContentLoaded', fn);
        }
    }

    ready(function () {
        var form = document.getElementById('doctor_form');
        if (!form || typeof Cropper === 'undefined') {
            return;
        }

        var fileInput = document.getElementById('id_photo');
        if (!fileInput || fileInput.type !== 'file') {
            return;
        }

        var panel = document.getElementById('doctor-photo-crop-panel');
        var img = document.getElementById('doctor-crop-source');
        var clearCheckbox = document.getElementById('photo-clear_id');
        var cropper = null;
        var objectUrl = null;
        var pendingNewFile = false;

        function revokeUrl() {
            if (objectUrl) {
                URL.revokeObjectURL(objectUrl);
                objectUrl = null;
            }
        }

        function destroyCropper() {
            if (cropper) {
                cropper.destroy();
                cropper = null;
            }
        }

        function hidePanel() {
            if (panel) {
                panel.hidden = true;
            }
            destroyCropper();
            revokeUrl();
            if (img) {
                img.src = '';
                img.removeAttribute('src');
            }
            pendingNewFile = false;
        }

        function showPanel() {
            if (panel) {
                panel.hidden = false;
            }
        }

        fileInput.addEventListener('change', function () {
            hidePanel();
            var file = fileInput.files && fileInput.files[0];
            if (!file || !file.type.match(/^image\//)) {
                return;
            }
            revokeUrl();
            objectUrl = URL.createObjectURL(file);
            img.src = objectUrl;
            showPanel();
            destroyCropper();
            cropper = new Cropper(img, {
                aspectRatio: 1,
                viewMode: 1,
                dragMode: 'move',
                autoCropArea: 0.85,
                restore: false,
                guides: true,
                center: true,
                highlight: true,
                cropBoxMovable: true,
                cropBoxResizable: true,
                toggleDragModeOnDblclick: false,
                preview: document.querySelector('.doctor-crop-preview-wrap'),
            });
            pendingNewFile = true;
        });

        if (clearCheckbox) {
            clearCheckbox.addEventListener('change', function () {
                if (clearCheckbox.checked) {
                    hidePanel();
                }
            });
        }

        form.addEventListener('submit', function (e) {
            if (!pendingNewFile || !cropper) {
                return;
            }
            e.preventDefault();
            var canvas = cropper.getCroppedCanvas({
                width: CROP_SIZE,
                height: CROP_SIZE,
                imageSmoothingEnabled: true,
                imageSmoothingQuality: 'high',
            });
            if (!canvas) {
                form.submit();
                return;
            }
            canvas.toBlob(
                function (blob) {
                    if (!blob) {
                        form.submit();
                        return;
                    }
                    var name = (fileInput.files[0] && fileInput.files[0].name) || 'photo.jpg';
                    if (/\.png$/i.test(name)) {
                        name = name.replace(/\.png$/i, '.jpg');
                    } else if (!/\.(jpe?g|webp)$/i.test(name)) {
                        name = 'photo.jpg';
                    }
                    var dt = new DataTransfer();
                    dt.items.add(new File([blob], name.replace(/\.[^.]+$/, '.jpg'), { type: 'image/jpeg' }));
                    fileInput.files = dt.files;
                    destroyCropper();
                    revokeUrl();
                    pendingNewFile = false;
                    if (panel) {
                        panel.hidden = true;
                    }
                    HTMLFormElement.prototype.submit.call(form);
                },
                'image/jpeg',
                JPEG_QUALITY
            );
        });
    });
})();
