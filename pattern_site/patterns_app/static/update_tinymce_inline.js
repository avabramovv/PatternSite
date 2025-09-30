(function ($) {
  const DEFAULT_PLUGINS = 'advlist lists link charmap code codesample';
  const DEFAULT_TOOLBAR = "undo redo | blocks | "
    "bold italic backcolor | alignleft aligncenter "
    "alignright alignjustify | bullist numlist outdent indent | "
    "removeformat | codesample | code | help";

  function $validTextareas($root) {
    return $root.find('textarea.tinymce-inline').filter(function () {
      var id = this.id || '';
      if (!id || id.indexOf('__prefix__') !== -1) return false;
      if ($(this).closest('.empty-form').length) return false;
      return true;
    });
  }

  function initTinyOn($root) {
    if (window.tinymce) {
      $validTextareas($root).each(function () {
        var id = this.id;
        if (!id || tinymce.get(id)) return;

        var size    = this.dataset?.tinySize || 'default';
        var plugins = this.dataset?.tinyPlugins || DEFAULT_PLUGINS;
        var toolbar = this.dataset?.tinyToolbar || DEFAULT_TOOLBAR;

        const opts = {
          target: this,
          branding: false,
          menubar: false,
          plugins: plugins,
          toolbar: toolbar,
          setup: function (editor) {
            editor.on('change input keyup', function () { editor.save(); });
          }
        };

        if (size === 'wide') { opts.height = 260; opts.width = 1100; }
        if (size === 'default'){ opts.height = 500; }

        tinymce.init(opts);
      });
      return;
    }

    if (window.tinyMCE) {
      $validTextareas($root).each(function () {
        var id = this.id;
        if (!tinyMCE.get(id)) tinyMCE.execCommand('mceAddControl', false, id);
      });
    }
  }

  $(function () { initTinyOn($(document)); });
  $(document).on('formset:added', function (event, $row) {
    var $el = $row && $row.jquery ? $row : $( $row );
    initTinyOn($el);
  });
})(django.jQuery);
