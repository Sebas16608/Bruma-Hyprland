#!/usr/bin/env python3
"""Atajos y galería de fondos, con Breeze-Dark heredado de la sesión."""
import os,pathlib,subprocess,sys
import gi
gi.require_version('Gtk','3.0')
from gi.repository import Gtk,GdkPixbuf,Pango,GLib
import wallpaper_model as wallpapers
import wallpaper_delete as removal
CONFIG=pathlib.Path(os.environ.get('XDG_CONFIG_HOME',pathlib.Path.home()/'.config'))

def error(parent,message):
    dialog=Gtk.MessageDialog(transient_for=parent,modal=True,message_type=Gtk.MessageType.ERROR,buttons=Gtk.ButtonsType.CLOSE,text=str(message))
    dialog.run();dialog.destroy()

class Shortcuts(Gtk.Window):
    def __init__(self):
        super().__init__(title='Atajos de teclado · Bruma')
        self.set_default_size(720,490);self.set_border_width(18);self.set_icon_name('preferences-desktop-keyboard-shortcuts')
        box=Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=12);self.add(box)
        searchrow=Gtk.Box(spacing=10);box.pack_start(searchrow,False,False,0)
        search=Gtk.SearchEntry();search.set_placeholder_text('Buscar: ventana, captura, monitor…');searchrow.pack_start(search,True,True,0)
        test=Gtk.Button(label='Probar teclas multimedia')
        test.connect('clicked',lambda *_:subprocess.Popen(['uwsm','app','--','python3',str(CONFIG/'bruma/bin/media-keys.py')]))
        searchrow.pack_end(test,False,False,0)
        scroll=Gtk.ScrolledWindow();box.pack_start(scroll,True,True,0)
        view=Gtk.TextView();view.set_editable(False);view.set_cursor_visible(False);view.set_monospace(True);view.set_left_margin(12);view.set_right_margin(12);view.set_top_margin(12);view.set_bottom_margin(12);scroll.add(view)
        self.text=(CONFIG/'bruma/ATAJOS.txt').read_text();view.get_buffer().set_text(self.text)
        search.connect('search-changed',lambda s:view.get_buffer().set_text('\n'.join(line for line in self.text.splitlines() if s.get_text().casefold() in line.casefold()) if s.get_text() else self.text))

class Wallpapers(Gtk.Window):
    def __init__(self):
        super().__init__(title='Fondos de pantalla · Bruma')
        self.set_default_size(760,530);self.set_border_width(18);self.set_icon_name('preferences-desktop-wallpaper')
        box=Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=12);self.add(box)
        header=Gtk.Box(spacing=12);box.pack_start(header,False,False,0)
        heading=Gtk.Label(xalign=0);heading.set_markup('<big><b>Fondos de pantalla</b></big>');header.pack_start(heading,True,True,0)
        add=Gtk.Button.new_from_icon_name('list-add-symbolic',Gtk.IconSize.BUTTON)
        add.set_label('Añadir fondos');add.set_always_show_image(True)
        add.get_style_context().add_class('suggested-action');add.connect('clicked',self.add_images);header.pack_end(add,False,False,0)
        destinations=Gtk.Box(spacing=0);destinations.get_style_context().add_class('linked')
        self.desktop_target=Gtk.RadioButton.new_with_label_from_widget(None,'Escritorio')
        self.lock_target=Gtk.RadioButton.new_with_label_from_widget(self.desktop_target,'Bloqueo / suspensión')
        for button in (self.desktop_target,self.lock_target):
            button.set_mode(False);destinations.pack_start(button,True,True,0)
        self.desktop_target.set_active(True);box.pack_start(destinations,False,False,0)
        scroll=Gtk.ScrolledWindow();scroll.set_policy(Gtk.PolicyType.NEVER,Gtk.PolicyType.AUTOMATIC);box.pack_start(scroll,True,True,0)
        self.gallery=Gtk.FlowBox();self.gallery.set_selection_mode(Gtk.SelectionMode.SINGLE)
        self.gallery.set_homogeneous(True);self.gallery.set_min_children_per_line(1);self.gallery.set_max_children_per_line(4)
        self.gallery.set_row_spacing(10);self.gallery.set_column_spacing(10);self.gallery.set_valign(Gtk.Align.START)
        self.gallery.set_activate_on_single_click(False);self.gallery.connect('selected-children-changed',self.selected)
        scroll.add(self.gallery)
        provider=Gtk.CssProvider();provider.load_from_data(b'flowboxchild { padding: 7px; border-radius: 8px; } flowboxchild:selected { background: #494153; color: #f3efff; }')
        self.gallery.get_style_context().add_provider(provider,Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
        self.provider=provider
        self.selection=Gtk.Label(label='Selecciona una miniatura.',xalign=0);self.selection.set_ellipsize(Pango.EllipsizeMode.MIDDLE);box.pack_start(self.selection,False,False,0)
        row=Gtk.Box(spacing=10);box.pack_start(row,False,False,0)
        self.fit=Gtk.ComboBoxText();self.fit.append('cover','Rellenar · recorta los bordes');self.fit.append('contain','Ajustar · imagen completa');self.fit.set_active_id('cover');row.pack_start(self.fit,True,True,0)
        self.delete_button=Gtk.Button.new_from_icon_name('user-trash-symbolic',Gtk.IconSize.BUTTON)
        self.delete_button.set_label('Eliminar');self.delete_button.set_always_show_image(True)
        self.delete_button.get_style_context().add_class('destructive-action');self.delete_button.connect('clicked',self.delete_image)
        row.pack_start(self.delete_button,False,False,0)
        self.apply_button=Gtk.Button(label='Aplicar fondo');self.apply_button.connect('clicked',self.apply);row.pack_end(self.apply_button,False,False,0)
        self.status=Gtk.Label(label='Elige una imagen y aplícala en todas tus pantallas.',xalign=0);self.status.set_line_wrap(True);box.pack_start(self.status,False,False,0)
        self.files=[]
        for button in (self.desktop_target,self.lock_target):button.connect('toggled',self.destination_changed)
        self.destination_changed(self.desktop_target)

    def target(self):
        return 'lock' if self.lock_target.get_active() else 'desktop'

    def destination_changed(self,button):
        if not button.get_active():return
        target=self.target();path,fit=wallpapers.current(target)
        self.fit.set_active_id(fit);self.fit.set_sensitive(target=='desktop')
        self.fit.set_tooltip_text('El fondo de bloqueo siempre rellena la pantalla.' if target=='lock' else 'Cómo ajustar la imagen en el escritorio.')
        self.apply_button.set_label('Aplicar al bloqueo' if target=='lock' else 'Aplicar al escritorio')
        self.refresh(path)
        actual='Actual: '+path.name+'. ' if path else ''
        self.status.set_text(actual+('Se muestra al bloquear o despertar. El escritorio conserva su fondo.' if target=='lock' else 'Se aplica al escritorio de todas tus pantallas. El bloqueo conserva su fondo.'))

    def selected_path(self):
        selected=self.gallery.get_selected_children()
        if not selected:return None
        index=selected[0].get_index()
        return self.files[index] if 0<=index<len(self.files) else None

    def selected(self,*_):
        path=self.selected_path();self.apply_button.set_sensitive(path is not None)
        reason=removal.unavailable(path)
        self.delete_button.set_sensitive(reason is None)
        self.delete_button.set_tooltip_text(reason or 'Enviar la copia seleccionada a la papelera')
        self.selection.set_text(path.name if path else 'Selecciona una miniatura.')

    def refresh(self,select=None):
        for child in self.gallery.get_children():self.gallery.remove(child)
        self.files=wallpapers.collection();chosen=None
        for path in self.files:
            child=Gtk.FlowBoxChild();child.set_tooltip_text(path.name)
            child.get_style_context().add_provider(self.provider,Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
            card=Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=7);child.add(card)
            image=Gtk.Image();image.set_size_request(166,96)
            try:image.set_from_pixbuf(GdkPixbuf.Pixbuf.new_from_file_at_scale(str(path),166,96,True))
            except Exception:image.set_from_icon_name('image-x-generic',Gtk.IconSize.DIALOG)
            card.pack_start(image,False,False,0)
            label=Gtk.Label(label=path.stem.replace('-',' ').replace('_',' ').capitalize())
            label.set_ellipsize(Pango.EllipsizeMode.END);label.set_max_width_chars(21);card.pack_start(label,False,False,0)
            self.gallery.add(child)
            if select and path==pathlib.Path(select):chosen=child
        self.gallery.show_all()
        if chosen is None and self.gallery.get_children():chosen=self.gallery.get_children()[0]
        if chosen:self.gallery.select_child(chosen)
        self.selected()

    def add_images(self,*_):
        chooser=Gtk.FileChooserDialog(title='Añadir fondos a tu colección',transient_for=self,action=Gtk.FileChooserAction.OPEN)
        chooser.add_buttons('Cancelar',Gtk.ResponseType.CANCEL,'Añadir',Gtk.ResponseType.OK);chooser.set_select_multiple(True)
        image_filter=Gtk.FileFilter();image_filter.set_name('Imágenes: PNG, JPG, WebP, JXL')
        for extension in wallpapers.EXTENSIONS:image_filter.add_pattern('*'+extension);image_filter.add_pattern('*'+extension.upper())
        chooser.add_filter(image_filter)
        if chooser.run()==Gtk.ResponseType.OK:
            selected=None
            try:
                paths=chooser.get_filenames()
                for path in paths:selected=wallpapers.import_image(path)
                self.refresh(selected);self.status.set_text(f'{len(paths)} imagen(es) añadida(s) a tu galería.')
            except Exception as exception:error(self,exception)
        chooser.destroy()

    def delete_image(self,*_):
        path=self.selected_path()
        reason=removal.unavailable(path)
        if reason:error(self,reason);return
        dialog=Gtk.MessageDialog(transient_for=self,modal=True,message_type=Gtk.MessageType.QUESTION,
            buttons=Gtk.ButtonsType.NONE,text='¿Eliminar esta imagen de la galería?')
        dialog.format_secondary_text(path.name+'\nSe enviará esta copia a la papelera. Los archivos fuera de la galería se conservan.')
        dialog.add_buttons('Cancelar',Gtk.ResponseType.CANCEL,'Mover a la papelera',Gtk.ResponseType.ACCEPT)
        dialog.set_default_response(Gtk.ResponseType.CANCEL)
        response=dialog.run();dialog.destroy()
        if response!=Gtk.ResponseType.ACCEPT:return
        try:
            removal.trash(path)
            self.refresh();self.status.set_text('Imagen enviada a la papelera. Puedes recuperarla desde Dolphin.')
        except Exception as exception:error(self,exception)

    def apply(self,*_):
        path=self.selected_path()
        if not path:return
        try:
            if self.target()=='lock':
                wallpapers.apply_lock(path)
                self.status.set_text('Fondo de bloqueo guardado. Aparecerá al bloquear o al despertar; prueba Super+L.')
            else:
                wallpapers.apply(path,self.fit.get_active_id())
                self.status.set_text('Fondo del escritorio aplicado. El fondo de bloqueo se conserva.')
            self.selected()
        except Exception as exception:error(self,exception)

if __name__=='__main__':
    app=Wallpapers() if len(sys.argv)>1 and sys.argv[1] in ('wallpapers','wallpapers-add') else Shortcuts()
    app.connect('destroy',Gtk.main_quit);app.show_all()
    if len(sys.argv)>1 and sys.argv[1]=='wallpapers-add':GLib.idle_add(lambda:(app.add_images(),False)[1])
    Gtk.main()
