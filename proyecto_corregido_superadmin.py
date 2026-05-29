import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import random
import re
import csv
import os
from datetime import datetime

# =========================
# COLORES Y FUENTES
# =========================
BG = "#eef4ff"
LEFT_BG = "#dbeafe"
LEFT_BG_2 = "#c7dcff"
RIGHT_BG = "#f8fbff"

TOPBAR = "#123b5d"
ACCENT = "#2dd4bf"
ACCENT_HOVER = "#14b8a6"
AZUL = "#2563eb"
AZUL_OSCURO = "#1d4ed8"

TEXT_DARK = "#0f172a"
TEXT_MID = "#475569"
TEXT_LIGHT = "#eaf6ff"
WHITE = "#ffffff"
INPUT_BG = "#f8fafc"

FONT_SCRIPT = ("Brush Script MT", 38, "bold")
FONT_TITLE = ("Segoe UI", 24, "bold")
FONT_SUBTITLE = ("Segoe UI", 12)
FONT_LABEL = ("Segoe UI", 11)
FONT_BUTTON = ("Segoe UI", 12, "bold")
FONT_SMALL = ("Segoe UI", 9)

# =========================
# USUARIOS, ROLES Y PERMISOS
# =========================
usuario_actual = None
rol_actual = None
permisos_actuales = []

usuarios_registrados = {
    # =========================
# SUPER ADMIN
# =========================
# El super admin SOLO tendrá acceso
# a sanciones generales.
# Ya no verá sanciones por área.
"admin": {
        "password": "1234",
        "rol": "superadmin",
        "permisos": [
            "adultos",
            "ninos",
            "rci",
            "registrar",
            "modificar",
            "asistencias",
            "sanciones"
        ]
    },
    "director_adultos": {
        "password": "adultos123",
        "rol": "director",
        "permisos": ["adultos", "registrar", "modificar", "asistencias", "sanciones_adultos"]
    },
    "director_infantil": {
        "password": "infantil123",
        "rol": "director",
        "permisos": ["ninos", "registrar", "modificar", "asistencias", "sanciones_ninos"]
    },
    "director_rci": {
        "password": "rci123",
        "rol": "director",
        "permisos": ["rci", "registrar", "modificar", "asistencias", "sanciones_rci"]
    },
    "operador1": {
        "password": "5678",
        "rol": "operador",
        "permisos": ["adultos", "ninos", "registrar", "modificar"]
    },
    "operador2": {
        "password": "9012",
        "rol": "operador",
        "permisos": ["adultos", "ninos", "registrar", "modificar"]
    },
    "operador3": {
        "password": "3456",
        "rol": "operador",
        "permisos": ["adultos", "ninos", "registrar", "modificar"]
    }
}

# =========================
# RUTAS DE ARCHIVOS
# =========================
ARCHIVO_ADULTOS = "registros_adultos.csv"
ARCHIVO_NINOS = "registros_ninos.csv"
ARCHIVO_RCI = "registros_rci.csv"
ARCHIVO_ASISTENCIAS = "registro_asistencias.csv"
ARCHIVO_NOMBRES_PROVISIONALES = "nombres_provisionales.csv"
ARCHIVO_SANCIONES = "registro_sanciones.csv"

# =========================
# ALMACENES DE CAMPOS
# =========================
campos_adultos = {}
campos_adultos_aval = {}

campos_nino = {}
tutores_data = []

campos_rci = {}
campos_rci_emergencia = {}

# =========================
# VENTANA PRINCIPAL
# =========================
root = tk.Tk()
root.title("Sistema de Bibliotecas")
root.geometry("1100x700")
root.configure(bg=BG)
root.resizable(True, True)

try:
    root.state("zoomed")
except Exception:
    try:
        root.attributes("-zoomed", True)
    except Exception:
        pass

# =========================
# ESTILOS TTK
# =========================
style = ttk.Style()
style.theme_use("clam")

style.configure(
    "Modern.TEntry",
    padding=6,
    fieldbackground=INPUT_BG,
    foreground=TEXT_DARK,
    borderwidth=1,
    relief="flat"
)

style.configure(
    "Modern.TCombobox",
    fieldbackground=INPUT_BG,
    background=INPUT_BG,
    foreground=TEXT_DARK,
    arrowsize=16,
    padding=4
)

style.configure(
    "Modern.Vertical.TScrollbar",
    troughcolor=WHITE,
    background=ACCENT,
    arrowcolor=TOPBAR,
    bordercolor=WHITE,
    lightcolor=WHITE,
    darkcolor=WHITE
)

style.configure(
    "Modern.Treeview",
    background=WHITE,
    foreground=TEXT_DARK,
    rowheight=28,
    fieldbackground=WHITE,
    borderwidth=0
)

style.configure(
    "Modern.Treeview.Heading",
    background=TOPBAR,
    foreground=WHITE,
    font=("Segoe UI", 10, "bold"),
    relief="flat"
)

# =========================
# CONTENEDOR DE PANTALLAS
# =========================
main_container = tk.Frame(root, bg=BG)
main_container.pack(fill="both", expand=True)

pantallas = {}

def mostrar_pantalla(nombre):
    for frame in pantallas.values():
        frame.pack_forget()
    pantallas[nombre].pack(fill="both", expand=True)

# =========================
# HELPERS DE COLOR
# =========================
def hex_to_rgb(color):
    color = color.lstrip("#")
    return tuple(int(color[i:i + 2], 16) for i in (0, 2, 4))

def rgb_to_hex(rgb):
    return "#%02x%02x%02x" % rgb

def blend_colors(c1, c2, t):
    r1, g1, b1 = hex_to_rgb(c1)
    r2, g2, b2 = hex_to_rgb(c2)
    r = int(r1 + (r2 - r1) * t)
    g = int(g1 + (g2 - g1) * t)
    b = int(b1 + (b2 - b1) * t)
    return rgb_to_hex((r, g, b))

# =========================
# BOTONES
# =========================
def rounded_button(parent, text, command, width=18, height=2, bg=ACCENT, fg=TEXT_DARK):
    return tk.Button(
        parent,
        text=text,
        command=command,
        font=FONT_BUTTON,
        bg=bg,
        fg=fg,
        activebackground=ACCENT_HOVER,
        activeforeground=fg,
        relief="flat",
        bd=0,
        cursor="hand2",
        width=width,
        height=height
    )

def rounded_back_button(parent, command):
    canvas = tk.Canvas(parent, width=140, height=42, bg=TOPBAR, highlightthickness=0)

    def draw_button(color):
        canvas.delete("all")
        radius = 16
        x1, y1, x2, y2 = 4, 4, 136, 38

        canvas.create_arc(x1, y1, x1 + radius * 2, y1 + radius * 2, start=90, extent=90, fill=color, outline=color)
        canvas.create_arc(x2 - radius * 2, y1, x2, y1 + radius * 2, start=0, extent=90, fill=color, outline=color)
        canvas.create_arc(x1, y2 - radius * 2, x1 + radius * 2, y2, start=180, extent=90, fill=color, outline=color)
        canvas.create_arc(x2 - radius * 2, y2 - radius * 2, x2, y2, start=270, extent=90, fill=color, outline=color)

        canvas.create_rectangle(x1 + radius, y1, x2 - radius, y2, fill=color, outline=color)
        canvas.create_rectangle(x1, y1 + radius, x2, y2 - radius, fill=color, outline=color)

        canvas.create_text(70, 21, text="← Regresar", fill=WHITE, font=("Segoe UI", 10, "bold"))

    draw_button("#1e4f75")

    def on_enter(event):
        draw_button(AZUL)

    def on_leave(event):
        draw_button("#1e4f75")

    def on_click(event):
        command()

    canvas.bind("<Enter>", on_enter)
    canvas.bind("<Leave>", on_leave)
    canvas.bind("<Button-1>", on_click)

    return canvas

# =========================
# HEADER
# =========================
def create_header(parent, title, show_back=False, back_command=None):
    header = tk.Frame(parent, bg=TOPBAR, height=72)
    header.pack(fill="x")
    header.pack_propagate(False)

    left = tk.Frame(header, bg=TOPBAR)
    left.pack(side="left", fill="y")

    if show_back:
        rounded_back_button(left, back_command).pack(side="left", padx=(16, 6), pady=15)

    tk.Label(
        left,
        text="Sistema de Bibliotecas",
        font=("Segoe UI", 18, "bold"),
        fg=WHITE,
        bg=TOPBAR
    ).pack(side="left", padx=18, pady=18)

    tk.Label(
        header,
        text=title,
        font=("Segoe UI", 13),
        fg="#dbeafe",
        bg=TOPBAR
    ).pack(side="right", padx=24)

# =========================
# FORMULARIOS
# =========================
def create_form_title(parent, title, subtitle, bg_color):
    tk.Label(parent, text=title, font=FONT_TITLE, fg=TEXT_LIGHT, bg=bg_color).pack(pady=(16, 4))
    tk.Label(parent, text=subtitle, font=FONT_SUBTITLE, fg="#dbeafe", bg=bg_color).pack()

def create_input(parent, text, row, col, width=16, bg_color=None):
    if bg_color is None:
        bg_color = parent.cget("bg")

    tk.Label(parent, text=text, font=FONT_LABEL, fg=TEXT_LIGHT, bg=bg_color).grid(
        row=row, column=col, sticky="w", padx=8, pady=(0, 6)
    )

    entry = ttk.Entry(parent, width=width, style="Modern.TEntry")
    entry.grid(row=row + 1, column=col, sticky="ew", padx=8, pady=(0, 14), ipady=3)
    return entry

def create_combo(parent, text, row, col, values, width=14, bg_color=None):
    if bg_color is None:
        bg_color = parent.cget("bg")

    tk.Label(parent, text=text, font=FONT_LABEL, fg=TEXT_LIGHT, bg=bg_color).grid(
        row=row, column=col, sticky="w", padx=8, pady=(0, 6)
    )

    combo = ttk.Combobox(
        parent,
        values=values,
        width=width,
        state="readonly",
        style="Modern.TCombobox"
    )
    combo.grid(row=row + 1, column=col, sticky="ew", padx=8, pady=(0, 14), ipady=1)
    combo.current(0)
    return combo

def create_file_selector(parent, label_text, row, col, dialog_title, preview_col=1, parent_window=None, bg_color=None):
    if bg_color is None:
        bg_color = parent.cget("bg")

    tk.Label(parent, text=label_text, font=FONT_LABEL, fg=TEXT_LIGHT, bg=bg_color).grid(
        row=row, column=col, sticky="w", padx=8, pady=(0, 6)
    )

    file_var = tk.StringVar(value="Ningún archivo seleccionado")

    tk.Label(
        parent,
        textvariable=file_var,
        font=FONT_SMALL,
        fg="#dbeafe",
        bg=bg_color,
        anchor="w",
        justify="left"
    ).grid(row=row + 1, column=preview_col, columnspan=2, sticky="w", padx=8)

    def choose_file():
        archivo = filedialog.askopenfilename(
            parent=parent_window if parent_window else root,
            title=dialog_title,
            filetypes=[("Imágenes", "*.png *.jpg *.jpeg *.webp")]
        )
        if archivo:
            nombre = archivo.split("/")[-1].split("\\")[-1]
            file_var.set(nombre)

    tk.Button(
        parent,
        text="Seleccionar archivo",
        command=choose_file,
        font=FONT_SMALL,
        bg=WHITE,
        fg=TEXT_DARK,
        relief="flat",
        bd=0,
        cursor="hand2",
        padx=10,
        pady=6
    ).grid(row=row + 1, column=col, sticky="w", padx=8, pady=(0, 14))

    return file_var

def activar_scroll_mousewheel(canvas):
    def _on_mousewheel(event):
        canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def _bind(_event):
        canvas.bind_all("<MouseWheel>", _on_mousewheel)

    def _unbind(_event):
        canvas.unbind_all("<MouseWheel>")

    canvas.bind("<Enter>", _bind)
    canvas.bind("<Leave>", _unbind)

# =========================
# FONDO GEOMÉTRICO
# =========================
def draw_network_background(canvas, width, height, seed=1):
    canvas.delete("bg")
    random.seed(seed)

    top_color = "#2daeff"
    middle_color = "#1f8fe8"
    bottom_color = "#0c2fb8"

    for y in range(height):
        if y < height * 0.45:
            t = y / max(1, int(height * 0.45))
            color = blend_colors(top_color, middle_color, t)
        else:
            t = (y - height * 0.45) / max(1, int(height * 0.55))
            color = blend_colors(middle_color, bottom_color, t)
        canvas.create_line(0, y, width, y, fill=color, tags="bg")

    points = []
    for _ in range(16):
        x = random.randint(0, width)
        y = random.randint(20, int(height * 0.28))
        points.append((x, y))

    for _ in range(40):
        x = random.randint(0, width)
        y = random.randint(int(height * 0.72), height - 10)
        points.append((x, y))

    for i in range(len(points)):
        x1, y1 = points[i]
        neighbors = []
        for j in range(len(points)):
            if i == j:
                continue
            x2, y2 = points[j]
            dist = ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5
            if dist < 180:
                neighbors.append((dist, x2, y2))

        neighbors.sort(key=lambda item: item[0])
        for _, x2, y2 in neighbors[:4]:
            line_color = "#6feeff" if y1 < height * 0.35 else "#3a8cff"
            canvas.create_line(x1, y1, x2, y2, fill=line_color, width=1, tags="bg")

    for x, y in points:
        pcolor = "#86f5ff" if y < height * 0.35 else "#4aa4ff"
        canvas.create_oval(x - 3, y - 3, x + 3, y + 3, fill=pcolor, outline="", tags="bg")

def create_network_card(parent, form_bg="#0f5f9f", border="#4ad7ff", seed=1):
    outer = tk.Frame(parent, bg=BG, bd=0, highlightthickness=0)
    outer.pack(fill="both", expand=True)

    canvas = tk.Canvas(outer, highlightthickness=0, bd=0, bg=BG)
    canvas.pack(fill="both", expand=True)

    form_frame = tk.Frame(canvas, bg=form_bg)

    def redraw(event=None):
        width = max(canvas.winfo_width(), 900)
        height = max(canvas.winfo_height(), 600)

        canvas.delete("all")
        draw_network_background(canvas, width, height, seed=seed)

        panel_w = min(1180, max(820, int(width * 0.78)))
        panel_h = min(760, max(500, int(height * 0.78)))

        x1 = (width - panel_w) // 2
        y1 = (height - panel_h) // 2
        x2 = x1 + panel_w
        y2 = y1 + panel_h

        canvas.create_rectangle(x1 + 10, y1 + 10, x2 + 10, y2 + 10, fill="#08213d", outline="")
        canvas.create_rectangle(x1, y1, x2, y2, fill=form_bg, outline=border, width=2)
        canvas.create_rectangle(x1, y1, x2, y1 + 10, fill="#5fe3ff", outline="")

        canvas.create_window(
            x1 + 20, y1 + 20,
            anchor="nw",
            width=panel_w - 40,
            height=panel_h - 40,
            window=form_frame
        )

    canvas.bind("<Configure>", redraw)
    outer.after(100, redraw)

    return outer, form_frame

def create_scrollable_form(parent, bg_color):
    container = tk.Frame(parent, bg=bg_color)
    container.pack(fill="both", expand=True, padx=10, pady=(10, 0))

    canvas = tk.Canvas(container, bg=bg_color, highlightthickness=0)
    scroll = ttk.Scrollbar(container, orient="vertical", command=canvas.yview, style="Modern.Vertical.TScrollbar")
    inner = tk.Frame(canvas, bg=bg_color)

    window = canvas.create_window((0, 0), window=inner, anchor="nw")

    def on_configure_inner(event):
        canvas.configure(scrollregion=canvas.bbox("all"))

    def on_configure_canvas(event):
        canvas.itemconfig(window, width=event.width)

    inner.bind("<Configure>", on_configure_inner)
    canvas.bind("<Configure>", on_configure_canvas)
    canvas.configure(yscrollcommand=scroll.set)

    canvas.pack(side="left", fill="both", expand=True, padx=(8, 0))
    scroll.pack(side="right", fill="y", padx=(0, 8), pady=10)

    activar_scroll_mousewheel(canvas)

    return inner

# =========================
# VALIDACIONES Y ARCHIVOS
# =========================
def obtener_texto(widget):
    if isinstance(widget, ttk.Combobox):
        return widget.get().strip()
    return widget.get().strip()

def validar_curp(curp):
    patron = r'^[A-Z][AEIOUX][A-Z]{2}\d{2}(0[1-9]|1[0-2])(0[1-9]|[12]\d|3[01])[HM](AS|BC|BS|CC|CL|CM|CS|CH|DF|DG|GT|GR|HG|JC|MC|MN|MS|NT|NL|OC|PL|QT|QR|SP|SL|SR|TC|TS|TL|VZ|YN|ZS|NE)[B-DF-HJ-NP-TV-Z]{3}[A-Z\d]\d$'
    return re.match(patron, curp.upper()) is not None

def validar_telefono(telefono):
    telefono_limpio = re.sub(r"\D", "", telefono)
    return len(telefono_limpio) == 10

def escribir_csv(ruta_archivo, datos):
    existe = os.path.exists(ruta_archivo)
    with open(ruta_archivo, "a", newline="", encoding="utf-8") as archivo:
        writer = csv.DictWriter(archivo, fieldnames=list(datos.keys()))
        if not existe:
            writer.writeheader()
        writer.writerow(datos)

def leer_csv(ruta_archivo):
    if not os.path.exists(ruta_archivo):
        return []
    with open(ruta_archivo, "r", newline="", encoding="utf-8") as archivo:
        return list(csv.DictReader(archivo))

def obtener_nombres_registrados_por_modulo(modulo):
    configuracion = {
        "Adultos": (ARCHIVO_ADULTOS, ["nombre_completo", "nombre"]),
        "Niños": (ARCHIVO_NINOS, ["nombre_nino", "nombre"]),
        "RCI": (ARCHIVO_RCI, ["nombre", "nombre_completo"]),
    }

    ruta, campos_posibles = configuracion.get(modulo, (None, []))
    nombres = []

    if ruta:
        for fila in leer_csv(ruta):
            for campo in campos_posibles:
                valor = fila.get(campo, "").strip()
                if valor:
                    nombres.append(valor)
                    break

    return sorted(set(nombres), key=lambda x: x.lower())

def set_entry_readonly(entry, valor):
    entry.configure(state="normal")
    entry.delete(0, tk.END)
    entry.insert(0, valor)
    entry.configure(state="readonly")

def limpiar_widgets(widget_dict):
    for widget in widget_dict.values():
        if isinstance(widget, ttk.Combobox):
            widget.current(0)
        else:
            widget.delete(0, tk.END)

def limpiar_adultos():
    limpiar_widgets(campos_adultos)
    limpiar_widgets(campos_adultos_aval)
    combo_aval_adultos.current(0)
    frame_aval_adultos.grid_remove()
    foto_adulto_var.set("Ningún archivo seleccionado")

def limpiar_ninos():
    limpiar_widgets(campos_nino)
    foto_nino_var.set("Ningún archivo seleccionado")
    for tutor in tutores_data:
        limpiar_widgets(tutor["campos"])
        tutor["foto_var"].set("Ningún archivo seleccionado")

def limpiar_rci():
    limpiar_widgets(campos_rci)
    limpiar_widgets(campos_rci_emergencia)
    combo_emergencia_rci.current(0)
    frame_emergencia_rci.grid_remove()

def validar_campos_obligatorios(datos, campos_requeridos):
    faltantes = [campo for campo in campos_requeridos if not str(datos.get(campo, "")).strip()]
    return faltantes

def guardar_adulto():
    datos = {
        "fecha_registro": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "usuario_sistema": usuario_actual,
        "nombre_completo": obtener_texto(campos_adultos["nombre_completo"]),
        "curp": obtener_texto(campos_adultos["curp"]).upper(),
        "folio": obtener_texto(campos_adultos["folio"]),
        "fecha_nacimiento": obtener_texto(campos_adultos["fecha_nacimiento"]),
        "sexo": obtener_texto(campos_adultos["sexo"]),
        "persona_discapacitada": obtener_texto(campos_adultos["persona_discapacitada"]),
        "foto": foto_adulto_var.get(),
        "tiene_aval": obtener_texto(combo_aval_adultos)
    }

    faltantes = validar_campos_obligatorios(
        datos,
        ["nombre_completo", "curp", "fecha_nacimiento", "sexo"]
    )
    if faltantes:
        messagebox.showerror("Error", f"Faltan campos obligatorios:\n- " + "\n- ".join(faltantes))
        return

    if not validar_curp(datos["curp"]):
        messagebox.showerror("Error", "La CURP del adulto no es válida.")
        return

    if datos["tiene_aval"] == "Sí":
        datos_aval = {
            "aval_nombre": obtener_texto(campos_adultos_aval["nombre"]),
            "aval_telefono": obtener_texto(campos_adultos_aval["telefono"]),
            "aval_curp": obtener_texto(campos_adultos_aval["curp"]).upper()
        }

        faltantes_aval = validar_campos_obligatorios(datos_aval, ["aval_nombre", "aval_telefono", "aval_curp"])
        if faltantes_aval:
            messagebox.showerror("Error", f"Faltan datos del aval:\n- " + "\n- ".join(faltantes_aval))
            return

        if not validar_telefono(datos_aval["aval_telefono"]):
            messagebox.showerror("Error", "El teléfono del aval debe tener 10 dígitos.")
            return

        if not validar_curp(datos_aval["aval_curp"]):
            messagebox.showerror("Error", "La CURP del aval no es válida.")
            return

        datos.update(datos_aval)
    else:
        datos.update({
            "aval_nombre": "",
            "aval_telefono": "",
            "aval_curp": ""
        })

    escribir_csv(ARCHIVO_ADULTOS, datos)
    messagebox.showinfo("Registro", "Adulto registrado y guardado correctamente.")
    limpiar_adultos()

def guardar_nino():
    datos_nino = {
        "fecha_registro": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "usuario_sistema": usuario_actual,
        "nombre_nino": obtener_texto(campos_nino["nombre_nino"]),
        "curp_nino": obtener_texto(campos_nino["curp"]).upper(),
        "folio_nino": obtener_texto(campos_nino["folio"]),
        "fecha_nacimiento_nino": obtener_texto(campos_nino["fecha_nacimiento"]),
        "sexo_nino": obtener_texto(campos_nino["sexo"]),
        "persona_discapacitada_nino": obtener_texto(campos_nino["persona_discapacitada"]),
        "foto_nino": foto_nino_var.get()
    }

    faltantes = validar_campos_obligatorios(
        datos_nino,
        ["nombre_nino", "curp_nino", "fecha_nacimiento_nino", "sexo_nino"]
    )
    if faltantes:
        messagebox.showerror("Error", f"Faltan campos obligatorios del niño:\n- " + "\n- ".join(faltantes))
        return

    if not validar_curp(datos_nino["curp_nino"]):
        messagebox.showerror("Error", "La CURP del niño no es válida.")
        return

    registro_final = datos_nino.copy()

    for idx, tutor in enumerate(tutores_data, start=1):
        nombre = obtener_texto(tutor["campos"]["nombre"])
        telefono = obtener_texto(tutor["campos"]["telefono"])
        curp = obtener_texto(tutor["campos"]["curp"]).upper()
        fecha_nacimiento = obtener_texto(tutor["campos"]["fecha_nacimiento"])
        sexo = obtener_texto(tutor["campos"]["sexo"])
        foto = tutor["foto_var"].get()

        if nombre or telefono or curp or fecha_nacimiento or sexo != "Seleccionar":
            faltantes_tutor = []
            if not nombre:
                faltantes_tutor.append("nombre")
            if not telefono:
                faltantes_tutor.append("teléfono")
            if not curp:
                faltantes_tutor.append("CURP")
            if not fecha_nacimiento:
                faltantes_tutor.append("fecha de nacimiento")
            if sexo == "Seleccionar":
                faltantes_tutor.append("sexo")

            if faltantes_tutor:
                messagebox.showerror(
                    "Error",
                    f"El tutor {idx} está incompleto.\nFaltan: " + ", ".join(faltantes_tutor)
                )
                return

            if not validar_telefono(telefono):
                messagebox.showerror("Error", f"El teléfono del tutor {idx} debe tener 10 dígitos.")
                return

            if not validar_curp(curp):
                messagebox.showerror("Error", f"La CURP del tutor {idx} no es válida.")
                return

        registro_final.update({
            f"tutor_{idx}_nombre": nombre,
            f"tutor_{idx}_telefono": telefono,
            f"tutor_{idx}_curp": curp,
            f"tutor_{idx}_fecha_nacimiento": fecha_nacimiento,
            f"tutor_{idx}_sexo": sexo,
            f"tutor_{idx}_foto": foto
        })

    escribir_csv(ARCHIVO_NINOS, registro_final)
    messagebox.showinfo("Registro", "Niño registrado y guardado correctamente.")
    limpiar_ninos()

def guardar_rci():
    datos = {
        "fecha_registro": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "usuario_sistema": usuario_actual,
        "nombre": obtener_texto(campos_rci["nombre"]),
        "curp": obtener_texto(campos_rci["curp"]).upper(),
        "fecha_nacimiento": obtener_texto(campos_rci["fecha_nacimiento"]),
        "sexo": obtener_texto(campos_rci["sexo"]),
        "folio": obtener_texto(campos_rci["folio"]),
        "escolaridad": obtener_texto(campos_rci["escolaridad"]),
        "usuario_emergencia": obtener_texto(combo_emergencia_rci)
    }

    faltantes = validar_campos_obligatorios(
        datos,
        ["nombre", "curp", "fecha_nacimiento", "sexo", "escolaridad"]
    )
    if faltantes:
        messagebox.showerror("Error", f"Faltan campos obligatorios:\n- " + "\n- ".join(faltantes))
        return

    if not validar_curp(datos["curp"]):
        messagebox.showerror("Error", "La CURP de RCI no es válida.")
        return

    if datos["usuario_emergencia"] == "Sí":
        datos_emergencia = {
            "emergencia_nombre": obtener_texto(campos_rci_emergencia["nombre"]),
            "emergencia_telefono": obtener_texto(campos_rci_emergencia["telefono"]),
            "emergencia_curp": obtener_texto(campos_rci_emergencia["curp"]).upper()
        }

        faltantes_emergencia = validar_campos_obligatorios(
            datos_emergencia,
            ["emergencia_nombre", "emergencia_telefono", "emergencia_curp"]
        )
        if faltantes_emergencia:
            messagebox.showerror(
                "Error",
                f"Faltan datos del usuario de emergencia:\n- " + "\n- ".join(faltantes_emergencia)
            )
            return

        if not validar_telefono(datos_emergencia["emergencia_telefono"]):
            messagebox.showerror("Error", "El teléfono del usuario de emergencia debe tener 10 dígitos.")
            return

        if not validar_curp(datos_emergencia["emergencia_curp"]):
            messagebox.showerror("Error", "La CURP del usuario de emergencia no es válida.")
            return

        datos.update(datos_emergencia)
    else:
        datos.update({
            "emergencia_nombre": "",
            "emergencia_telefono": "",
            "emergencia_curp": ""
        })

    escribir_csv(ARCHIVO_RCI, datos)
    messagebox.showinfo("Registro", "Registro RCI guardado correctamente.")
    limpiar_rci()

# =========================
# PERMISOS Y ACCIONES
# =========================
def tiene_permiso(permiso):
    return permiso in permisos_actuales

def accion_guardar(tipo_registro):
    if not tiene_permiso("registrar"):
        messagebox.showerror("Acceso denegado", "No tienes permiso para registrar.")
        return

    if tipo_registro == "Adulto":
        guardar_adulto()
    elif tipo_registro == "Niño":
        guardar_nino()
    elif tipo_registro == "RCI":
        guardar_rci()

def accion_modificar(tipo_registro):
    if tiene_permiso("modificar"):
        messagebox.showinfo(
            "Modificar",
            f"{tipo_registro} listo para modificación.\nSi quieres, después te puedo agregar búsqueda y edición real."
        )
    else:
        messagebox.showerror("Acceso denegado", "No tienes permiso para modificar.")

def abrir_modulo(nombre_modulo, nombre_pantalla):
    if nombre_pantalla in ["asist_adultos", "asist_ninos", "asist_rci"]:
        if "asistencias" in permisos_actuales or nombre_modulo in permisos_actuales:
            preparar_pantalla_asistencia(nombre_pantalla)
            mostrar_pantalla(nombre_pantalla)
        else:
            messagebox.showerror("Acceso denegado", "No tienes permiso para entrar a este módulo.")
        return

    if nombre_modulo in permisos_actuales:
        mostrar_pantalla(nombre_pantalla)
    else:
        messagebox.showerror("Acceso denegado", "No tienes permiso para entrar a este módulo.")

def login():
    global usuario_actual, rol_actual, permisos_actuales

    user = usuario.get().strip()
    password = clave.get().strip()

    if user in usuarios_registrados:
        datos_usuario = usuarios_registrados[user]

        if datos_usuario["password"] == password:
            usuario_actual = user
            rol_actual = datos_usuario["rol"]
            permisos_actuales = datos_usuario["permisos"]

            actualizar_menu()
            mostrar_pantalla("menu")
            messagebox.showinfo("Bienvenido", f"Bienvenido {usuario_actual} - Rol: {rol_actual}")
        else:
            messagebox.showerror("Error", "Contraseña incorrecta")
    else:
        messagebox.showerror("Error", "Usuario no existe")

def cerrar_sesion():
    global usuario_actual, rol_actual, permisos_actuales

    usuario_actual = None
    rol_actual = None
    permisos_actuales = []

    usuario.delete(0, tk.END)
    clave.delete(0, tk.END)
    mostrar_pantalla("login")

# =========================
# PANTALLA LOGIN
# =========================
frame_login = tk.Frame(main_container, bg=BG)
pantallas["login"] = frame_login

left_panel = tk.Frame(frame_login, bg=LEFT_BG)
left_panel.pack(side="left", fill="both", expand=True)

left_overlay = tk.Frame(left_panel, bg=LEFT_BG_2)
left_overlay.pack(fill="both", expand=True)

circle1 = tk.Canvas(left_overlay, width=220, height=220, bg=LEFT_BG_2, highlightthickness=0)
circle1.place(relx=0.60, rely=0.08)
circle1.create_oval(10, 10, 210, 210, fill="#dbeafe", outline="#dbeafe")

circle2 = tk.Canvas(left_overlay, width=180, height=180, bg=LEFT_BG_2, highlightthickness=0)
circle2.place(relx=0.04, rely=0.78)
circle2.create_oval(10, 10, 170, 170, fill="#bcd7ff", outline="#bcd7ff")

tk.Label(left_overlay, text="Biblio", font=FONT_SCRIPT, fg=AZUL, bg=LEFT_BG_2).place(x=78, y=68)
tk.Label(left_overlay, text="Login", font=("Segoe UI", 42, "bold"), fg=TEXT_DARK, bg=LEFT_BG_2).place(x=78, y=255)
tk.Label(
    left_overlay,
    text="Accede al sistema\nde bibliotecas",
    font=("Segoe UI", 24),
    fg=TEXT_MID,
    bg=LEFT_BG_2,
    justify="left"
).place(x=82, y=340)

right_panel = tk.Frame(frame_login, bg=RIGHT_BG)
right_panel.pack(side="right", fill="both", expand=True)

shadow = tk.Frame(right_panel, bg="#d9e6f7", width=380, height=430)
shadow.place(relx=0.5, rely=0.5, anchor="center", x=8, y=8)

login_card = tk.Frame(right_panel, bg=WHITE, width=380, height=430)
login_card.place(relx=0.5, rely=0.5, anchor="center")
login_card.pack_propagate(False)

tk.Frame(login_card, bg=AZUL, height=8).pack(fill="x")

card_inner = tk.Frame(login_card, bg=WHITE)
card_inner.pack(fill="both", expand=True, padx=35, pady=26)

tk.Label(card_inner, text="Bienvenido", font=("Segoe UI", 24, "bold"), fg=TEXT_DARK, bg=WHITE).pack(anchor="w", pady=(6, 4))
tk.Label(card_inner, text="Inicia sesión para continuar", font=("Segoe UI", 11), fg=TEXT_MID, bg=WHITE).pack(anchor="w", pady=(0, 28))
tk.Label(card_inner, text="Usuario", font=("Segoe UI", 10, "bold"), fg=TEXT_MID, bg=WHITE).pack(anchor="w", pady=(0, 6))

usuario = ttk.Entry(card_inner, width=32, style="Modern.TEntry")
usuario.pack(ipady=5, pady=(0, 18), fill="x")

tk.Label(card_inner, text="Contraseña", font=("Segoe UI", 10, "bold"), fg=TEXT_MID, bg=WHITE).pack(anchor="w", pady=(0, 6))

clave = ttk.Entry(card_inner, width=32, show="*", style="Modern.TEntry")
clave.pack(ipady=5, pady=(0, 28), fill="x")

usuario.bind("<Return>", lambda event: login())
clave.bind("<Return>", lambda event: login())

tk.Button(
    card_inner,
    text="Entrar ahora",
    font=("Segoe UI", 11, "bold"),
    bg=AZUL,
    fg=WHITE,
    activebackground=AZUL_OSCURO,
    activeforeground=WHITE,
    relief="flat",
    bd=0,
    cursor="hand2",
    command=login
).pack(fill="x", ipady=10)

tk.Label(
    card_inner,
    text="Sistema de bibliotecas",
    font=("Segoe UI", 9),
    fg="#94a3b8",
    bg=WHITE
).pack(pady=(28, 0))

# =========================
# PANTALLA MENÚ
# =========================
frame_menu = tk.Frame(main_container, bg=BG)
pantallas["menu"] = frame_menu

create_header(frame_menu, "Menú principal", show_back=True, back_command=cerrar_sesion)

body_menu_outer = tk.Frame(frame_menu, bg=BG)
body_menu_outer.pack(fill="both", expand=True)

body_menu_canvas = tk.Canvas(body_menu_outer, bg=BG, highlightthickness=0)
body_menu_scroll = ttk.Scrollbar(
    body_menu_outer,
    orient="vertical",
    command=body_menu_canvas.yview,
    style="Modern.Vertical.TScrollbar"
)
body_menu = tk.Frame(body_menu_canvas, bg=BG)

body_menu_window = body_menu_canvas.create_window((0, 0), window=body_menu, anchor="nw")

def _actualizar_scroll_menu(event=None):
    body_menu_canvas.configure(scrollregion=body_menu_canvas.bbox("all"))

def _ajustar_ancho_menu(event):
    body_menu_canvas.itemconfig(body_menu_window, width=event.width)

body_menu.bind("<Configure>", _actualizar_scroll_menu)
body_menu_canvas.bind("<Configure>", _ajustar_ancho_menu)
body_menu_canvas.configure(yscrollcommand=body_menu_scroll.set)
body_menu_canvas.pack(side="left", fill="both", expand=True)
body_menu_scroll.pack(side="right", fill="y")
activar_scroll_mousewheel(body_menu_canvas)

tk.Label(body_menu, text="Selecciona una biblioteca", font=("Segoe UI", 26, "bold"), fg=TEXT_DARK, bg=BG).pack(pady=(40, 10))
tk.Label(body_menu, text="Elige el módulo en el que deseas registrar información.", font=FONT_SUBTITLE, fg=TEXT_MID, bg=BG).pack(pady=(0, 20))

info_usuario_menu = tk.Label(body_menu, text="", font=("Segoe UI", 11, "bold"), fg=AZUL_OSCURO, bg=BG)
info_usuario_menu.pack(pady=(0, 20))

cards = tk.Frame(body_menu, bg=BG)
cards.pack(pady=10)

def menu_card(parent, title, desc, command):
    card = tk.Frame(parent, bg=WHITE, width=230, height=220)
    card.pack_propagate(False)

    tk.Frame(card, bg="#15689a", height=12).pack(fill="x")

    inner = tk.Frame(card, bg=WHITE)
    inner.pack(fill="both", expand=True)

    tk.Label(inner, text=title, font=("Segoe UI", 18, "bold"), fg=TEXT_DARK, bg=WHITE).pack(pady=(26, 10))
    tk.Label(inner, text=desc, font=("Segoe UI", 10), fg=TEXT_MID, bg=WHITE, justify="center", wraplength=180).pack(pady=(0, 20))
    rounded_button(inner, "Entrar", command, width=14, height=1).pack()
    return card

def actualizar_menu():
    for widget in cards.winfo_children():
        widget.destroy()

    info_usuario_menu.config(text=f"Usuario: {usuario_actual} | Rol: {rol_actual}")

    col = 0

    if "ninos" in permisos_actuales:
        menu_card(
            cards,
            "Biblioteca Niños",
            "Registro y modificación de menores y tutores.",
            lambda: abrir_modulo("ninos", "ninos")
        ).grid(row=0, column=col, padx=18)
        col += 1

    if "adultos" in permisos_actuales:
        menu_card(
            cards,
            "Biblioteca Adultos",
            "Registro y modificación de usuarios adultos.",
            lambda: abrir_modulo("adultos", "adultos")
        ).grid(row=0, column=col, padx=18)
        col += 1

    if "rci" in permisos_actuales:
        menu_card(
            cards,
            "RCI",
            "Acceso al módulo institucional.",
            lambda: abrir_modulo("rci", "rci")
        ).grid(row=0, column=col, padx=18)
        col += 1

    fila_asistencias = 1
    col_asistencias = 0

    if "ninos" in permisos_actuales and "asistencias" in permisos_actuales:
        menu_card(
            cards,
            "Asist. Niños",
            "Entradas y salidas de biblioteca niños.",
            lambda: abrir_modulo("ninos", "asist_ninos")
        ).grid(row=fila_asistencias, column=col_asistencias, padx=18, pady=(28, 0))
        col_asistencias += 1

    if "adultos" in permisos_actuales and "asistencias" in permisos_actuales:
        menu_card(
            cards,
            "Asist. Adultos",
            "Entradas y salidas de biblioteca adultos.",
            lambda: abrir_modulo("adultos", "asist_adultos")
        ).grid(row=fila_asistencias, column=col_asistencias, padx=18, pady=(28, 0))
        col_asistencias += 1

    if "rci" in permisos_actuales and "asistencias" in permisos_actuales:
        menu_card(
            cards,
            "Asist. RCI",
            "Entradas y salidas del módulo RCI.",
            lambda: abrir_modulo("rci", "asist_rci")
        ).grid(row=fila_asistencias, column=col_asistencias, padx=18, pady=(28, 0))

    fila_sanciones = 2
    col_sanciones = 0

    if "sanciones" in permisos_actuales and rol_actual == "superadmin":
        menu_card(
            cards,
            "Sanciones General",
            "Control de sanciones de todas las áreas.",
            lambda: (preparar_pantalla_sanciones("sanciones"), mostrar_pantalla("sanciones"))
        ).grid(row=fila_sanciones, column=col_sanciones, padx=18, pady=(28, 0))
        col_sanciones += 1

    if "sanciones_ninos" in permisos_actuales:
        menu_card(
            cards,
            "Sanc. Niños",
            "Sanciones solo de biblioteca niños.",
            lambda: (preparar_pantalla_sanciones("sanciones_ninos"), mostrar_pantalla("sanciones_ninos"))
        ).grid(row=fila_sanciones, column=col_sanciones, padx=18, pady=(28, 0))
        col_sanciones += 1

    if "sanciones_adultos" in permisos_actuales:
        menu_card(
            cards,
            "Sanc. Adultos",
            "Sanciones solo de biblioteca adultos.",
            lambda: (preparar_pantalla_sanciones("sanciones_adultos"), mostrar_pantalla("sanciones_adultos"))
        ).grid(row=fila_sanciones, column=col_sanciones, padx=18, pady=(28, 0))
        col_sanciones += 1

    if "sanciones_rci" in permisos_actuales:
        menu_card(
            cards,
            "Sanc. RCI",
            "Sanciones solo del módulo RCI.",
            lambda: (preparar_pantalla_sanciones("sanciones_rci"), mostrar_pantalla("sanciones_rci"))
        ).grid(row=fila_sanciones, column=col_sanciones, padx=18, pady=(28, 0))

# =========================
# PANTALLA ADULTOS
# =========================
frame_adultos = tk.Frame(main_container, bg=BG)
pantallas["adultos"] = frame_adultos

create_header(frame_adultos, "Registro adultos", show_back=True, back_command=lambda: mostrar_pantalla("menu"))

body_adultos = tk.Frame(frame_adultos, bg=BG)
body_adultos.pack(fill="both", expand=True)

adultos_outer, card_adultos = create_network_card(body_adultos, form_bg="#0f5f9f", border="#55dfff", seed=2)

create_form_title(
    card_adultos,
    "Registra un adulto",
    "Completa la información para dar de alta al usuario en la biblioteca.",
    "#0f5f9f"
)

adultos_scroll = create_scrollable_form(card_adultos, "#0f5f9f")

form_adultos = tk.Frame(adultos_scroll, bg="#0f5f9f")
form_adultos.pack(fill="x", padx=22, pady=10)

for col in range(3):
    form_adultos.grid_columnconfigure(col, weight=1, minsize=220)

campos_adultos["nombre_completo"] = create_input(form_adultos, "Nombre completo", 0, 0, bg_color="#0f5f9f")
campos_adultos["curp"] = create_input(form_adultos, "CURP", 0, 1, bg_color="#0f5f9f")
campos_adultos["folio"] = create_input(form_adultos, "Folio", 0, 2, bg_color="#0f5f9f")

campos_adultos["fecha_nacimiento"] = create_input(form_adultos, "Fecha de nacimiento", 2, 0, bg_color="#0f5f9f")
campos_adultos["sexo"] = create_combo(form_adultos, "Sexo", 2, 1, ["Seleccionar", "Masculino", "Femenino", "Otro"], bg_color="#0f5f9f")
combo_aval_adultos = create_combo(form_adultos, "¿Tiene aval?", 2, 2, ["Seleccionar", "Sí", "No"], bg_color="#0f5f9f")

campos_adultos["persona_discapacitada"] = create_combo(
    form_adultos, "Persona discapacitada", 4, 0, ["Seleccionar", "Sí", "No"], bg_color="#0f5f9f"
)

foto_adulto_var = create_file_selector(
    form_adultos,
    "Foto",
    4,
    1,
    "Seleccionar foto del adulto",
    preview_col=2,
    parent_window=root,
    bg_color="#0f5f9f"
)

frame_aval_adultos = tk.Frame(form_adultos, bg="#0f5f9f")
frame_aval_adultos.grid(row=6, column=0, columnspan=3, sticky="ew")

for col in range(3):
    frame_aval_adultos.grid_columnconfigure(col, weight=1, minsize=220)

campos_adultos_aval["nombre"] = create_input(frame_aval_adultos, "Nombre del aval", 0, 0, bg_color="#0f5f9f")
campos_adultos_aval["telefono"] = create_input(frame_aval_adultos, "Teléfono del aval", 0, 1, bg_color="#0f5f9f")
campos_adultos_aval["curp"] = create_input(frame_aval_adultos, "CURP del aval", 0, 2, bg_color="#0f5f9f")

frame_aval_adultos.grid_remove()

def toggle_aval_adultos(event=None):
    if combo_aval_adultos.get() == "Sí":
        frame_aval_adultos.grid()
    else:
        frame_aval_adultos.grid_remove()

combo_aval_adultos.bind("<<ComboboxSelected>>", toggle_aval_adultos)

tk.Frame(adultos_scroll, bg="#0f5f9f", height=8).pack()

botones_adultos = tk.Frame(adultos_scroll, bg="#0f5f9f")
botones_adultos.pack(pady=(10, 18))

rounded_button(
    botones_adultos,
    "Guardar registro",
    lambda: accion_guardar("Adulto"),
    width=18,
    height=2
).pack(side="left", padx=10)

rounded_button(
    botones_adultos,
    "Modificar registro",
    lambda: accion_modificar("Adulto"),
    width=18,
    height=2,
    bg="#93c5fd",
    fg=TEXT_DARK
).pack(side="left", padx=10)

# =========================
# PANTALLA NIÑOS
# =========================
frame_ninos = tk.Frame(main_container, bg=BG)
pantallas["ninos"] = frame_ninos

create_header(frame_ninos, "Registro niños", show_back=True, back_command=lambda: mostrar_pantalla("menu"))

body_ninos = tk.Frame(frame_ninos, bg=BG)
body_ninos.pack(fill="both", expand=True)

ninos_outer, card_ninos = create_network_card(body_ninos, form_bg="#0b5a96", border="#66e0ff", seed=5)

create_form_title(
    card_ninos,
    "Registra un niño",
    "Completa la información del menor y de sus tutores autorizados.",
    "#0b5a96"
)

frame_scroll_ninos = create_scrollable_form(card_ninos, "#0b5a96")
frame_scroll_ninos.grid_columnconfigure(0, weight=1)

child_section = tk.Frame(frame_scroll_ninos, bg="#0b5a96")
child_section.grid(row=0, column=0, sticky="ew", padx=22, pady=8)

for col in range(3):
    child_section.grid_columnconfigure(col, weight=1, minsize=220)

tk.Label(
    child_section,
    text="Datos del niño",
    font=("Segoe UI", 16, "bold"),
    fg=WHITE,
    bg="#0b5a96"
).grid(row=0, column=0, columnspan=3, pady=(0, 18))

campos_nino["nombre_nino"] = create_input(child_section, "Nombre del niño", 1, 0, bg_color="#0b5a96")
campos_nino["curp"] = create_input(child_section, "CURP", 1, 1, bg_color="#0b5a96")
campos_nino["folio"] = create_input(child_section, "Folio", 1, 2, bg_color="#0b5a96")

campos_nino["fecha_nacimiento"] = create_input(child_section, "Fecha de nacimiento", 3, 0, bg_color="#0b5a96")
campos_nino["sexo"] = create_combo(child_section, "Sexo", 3, 1, ["Seleccionar", "Masculino", "Femenino", "Otro"], bg_color="#0b5a96")
campos_nino["persona_discapacitada"] = create_combo(
    child_section, "Persona discapacitada", 3, 2, ["Seleccionar", "Sí", "No"], bg_color="#0b5a96"
)

foto_nino_var = create_file_selector(
    child_section,
    "Foto del niño",
    5,
    0,
    "Seleccionar foto del niño",
    preview_col=1,
    parent_window=root,
    bg_color="#0b5a96"
)

tk.Label(
    frame_scroll_ninos,
    text="Datos de tutores",
    font=("Segoe UI", 16, "bold"),
    fg=TEXT_LIGHT,
    bg="#0b5a96"
).grid(row=1, column=0, pady=(18, 14))

fila = 2
for i in range(3):
    bloque = tk.Frame(
        frame_scroll_ninos,
        bg="#0a497b",
        highlightthickness=1,
        highlightbackground="#39cfff"
    )
    bloque.grid(row=fila, column=0, sticky="ew", padx=22, pady=8)

    tk.Label(
        bloque,
        text="Tutor autorizado",
        font=("Segoe UI", 14, "bold"),
        fg=WHITE,
        bg="#0a497b"
    ).pack(pady=(14, 10))

    form_tutor = tk.Frame(bloque, bg="#0a497b")
    form_tutor.pack(fill="x", padx=16, pady=(0, 10))

    for col in range(3):
        form_tutor.grid_columnconfigure(col, weight=1, minsize=220)

    tutor_campos = {}
    tutor_campos["nombre"] = create_input(form_tutor, "Nombre completo", 0, 0, bg_color="#0a497b")
    tutor_campos["telefono"] = create_input(form_tutor, "Teléfono", 0, 1, bg_color="#0a497b")
    tutor_campos["curp"] = create_input(form_tutor, "CURP", 0, 2, bg_color="#0a497b")

    tutor_campos["fecha_nacimiento"] = create_input(form_tutor, "Fecha de nacimiento", 2, 0, bg_color="#0a497b")
    tutor_campos["sexo"] = create_combo(form_tutor, "Sexo", 2, 1, ["Seleccionar", "Masculino", "Femenino", "Otro"], bg_color="#0a497b")

    foto_var = create_file_selector(
        form_tutor,
        "Foto del tutor",
        4,
        0,
        "Seleccionar foto del tutor",
        preview_col=1,
        parent_window=root,
        bg_color="#0a497b"
    )

    tutores_data.append({
        "campos": tutor_campos,
        "foto_var": foto_var
    })

    fila += 1

botones_ninos = tk.Frame(frame_scroll_ninos, bg="#0b5a96")
botones_ninos.grid(row=fila, column=0, pady=(14, 20))

rounded_button(
    botones_ninos,
    "Guardar registro",
    lambda: accion_guardar("Niño"),
    width=18,
    height=2
).pack(side="left", padx=10)

rounded_button(
    botones_ninos,
    "Modificar registro",
    lambda: accion_modificar("Niño"),
    width=18,
    height=2,
    bg="#93c5fd",
    fg=TEXT_DARK
).pack(side="left", padx=10)

# =========================
# PANTALLA RCI
# =========================
frame_rci = tk.Frame(main_container, bg=BG)
pantallas["rci"] = frame_rci

create_header(frame_rci, "RCI", show_back=True, back_command=lambda: mostrar_pantalla("menu"))

body_rci = tk.Frame(frame_rci, bg=BG)
body_rci.pack(fill="both", expand=True)

rci_outer, card_rci = create_network_card(body_rci, form_bg="#0c5c99", border="#59dbff", seed=9)

create_form_title(
    card_rci,
    "Sistema RCI",
    "Completa la información institucional.",
    "#0c5c99"
)

rci_scroll = create_scrollable_form(card_rci, "#0c5c99")

form_rci = tk.Frame(rci_scroll, bg="#0c5c99")
form_rci.pack(fill="x", padx=22, pady=10)

for col in range(3):
    form_rci.grid_columnconfigure(col, weight=1, minsize=220)

campos_rci["nombre"] = create_input(form_rci, "Nombre", 0, 0, bg_color="#0c5c99")
campos_rci["curp"] = create_input(form_rci, "CURP", 0, 1, bg_color="#0c5c99")
campos_rci["fecha_nacimiento"] = create_input(form_rci, "Fecha de nacimiento", 0, 2, bg_color="#0c5c99")

campos_rci["escolaridad"] = create_combo(
    form_rci,
    "Escolaridad",
    2,
    0,
    ["Seleccionar", "Primaria", "Secundaria", "Preparatoria", "Licenciatura"],
    bg_color="#0c5c99"
)

campos_rci["sexo"] = create_combo(
    form_rci,
    "Sexo",
    2,
    1,
    ["Seleccionar", "Masculino", "Femenino", "Otro"],
    bg_color="#0c5c99"
)

combo_emergencia_rci = create_combo(
    form_rci,
    "¿Usuario de emergencia?",
    2,
    2,
    ["Seleccionar", "Sí", "No"],
    bg_color="#0c5c99"
)

campos_rci["folio"] = create_input(form_rci, "Folio", 4, 0, bg_color="#0c5c99")

frame_emergencia_rci = tk.Frame(form_rci, bg="#0c5c99")
frame_emergencia_rci.grid(row=6, column=0, columnspan=3, sticky="ew")

for col in range(3):
    frame_emergencia_rci.grid_columnconfigure(col, weight=1, minsize=220)

campos_rci_emergencia["nombre"] = create_input(frame_emergencia_rci, "Nombre completo", 0, 0, bg_color="#0c5c99")
campos_rci_emergencia["telefono"] = create_input(frame_emergencia_rci, "Teléfono", 0, 1, bg_color="#0c5c99")
campos_rci_emergencia["curp"] = create_input(frame_emergencia_rci, "CURP", 0, 2, bg_color="#0c5c99")

frame_emergencia_rci.grid_remove()

def toggle_emergencia_rci(event=None):
    if combo_emergencia_rci.get() == "Sí":
        frame_emergencia_rci.grid()
    else:
        frame_emergencia_rci.grid_remove()

combo_emergencia_rci.bind("<<ComboboxSelected>>", toggle_emergencia_rci)

botones_rci = tk.Frame(rci_scroll, bg="#0c5c99")
botones_rci.pack(pady=(10, 18))

rounded_button(
    botones_rci,
    "Guardar registro",
    lambda: accion_guardar("RCI"),
    width=18,
    height=2
).pack(side="left", padx=10)

rounded_button(
    botones_rci,
    "Modificar registro",
    lambda: accion_modificar("RCI"),
    width=18,
    height=2,
    bg="#93c5fd",
    fg=TEXT_DARK
).pack(side="left", padx=10)

# =========================
# PANTALLAS ASISTENCIAS
# =========================
asistencias_widgets = {}
MODULOS_ASISTENCIA = {
    "asist_adultos": "Adultos",
    "asist_ninos": "Niños",
    "asist_rci": "RCI",
}

def crear_pantalla_asistencia(nombre_pantalla, modulo):
    frame = tk.Frame(main_container, bg=BG)
    pantallas[nombre_pantalla] = frame

    create_header(frame, f"Asistencias {modulo}", show_back=True, back_command=lambda: mostrar_pantalla("menu"))

    body_outer = tk.Frame(frame, bg=BG)
    body_outer.pack(fill="both", expand=True)

    body_canvas = tk.Canvas(body_outer, bg=BG, highlightthickness=0)
    body_scroll = ttk.Scrollbar(
        body_outer,
        orient="vertical",
        command=body_canvas.yview,
        style="Modern.Vertical.TScrollbar"
    )
    body = tk.Frame(body_canvas, bg=BG)
    body_window = body_canvas.create_window((0, 0), window=body, anchor="nw")

    def _actualizar_scroll_asistencia(event=None):
        body_canvas.configure(scrollregion=body_canvas.bbox("all"))

    def _ajustar_ancho_asistencia(event):
        body_canvas.itemconfig(body_window, width=event.width)

    body.bind("<Configure>", _actualizar_scroll_asistencia)
    body_canvas.bind("<Configure>", _ajustar_ancho_asistencia)
    body_canvas.configure(yscrollcommand=body_scroll.set)
    body_canvas.pack(side="left", fill="both", expand=True)
    body_scroll.pack(side="right", fill="y")
    activar_scroll_mousewheel(body_canvas)

    body.grid_columnconfigure(0, weight=4, minsize=580)
    body.grid_columnconfigure(1, weight=5, minsize=620)
    body.grid_rowconfigure(0, weight=1)
    body.grid_rowconfigure(0, weight=1)

    panel_form = tk.Frame(body, bg="#0f5f9f", highlightthickness=2, highlightbackground="#55dfff")
    panel_form.grid(row=0, column=0, sticky="nsew", padx=(28, 14), pady=24)

    tk.Frame(panel_form, bg="#5fe3ff", height=10).pack(fill="x")
    tk.Label(panel_form, text=f"Registrar asistencia {modulo}", font=FONT_TITLE, fg=TEXT_LIGHT, bg="#0f5f9f").pack(anchor="w", padx=22, pady=(20, 4))
    tk.Label(
        panel_form,
        text="Selecciona un usuario registrado. La fecha y las horas se capturan automáticamente.",
        font=FONT_SUBTITLE,
        fg="#dbeafe",
        bg="#0f5f9f",
        justify="left",
        wraplength=430
    ).pack(anchor="w", padx=22, pady=(0, 18))

    form = tk.Frame(panel_form, bg="#0f5f9f")
    form.pack(fill="x", padx=22, pady=(10, 6))
    for c in range(2):
        form.grid_columnconfigure(c, weight=1, minsize=220)

    combo_nombre = create_combo(form, "Nombre registrado", 0, 0, ["Cargando..."], width=28, bg_color="#0f5f9f")
    entry_fecha = create_input(form, "Fecha (AAAA-MM-DD)", 0, 1, width=20, bg_color="#0f5f9f")
    entry_hora_entrada = create_input(form, "Hora de entrada (HH:MM)", 2, 0, width=18, bg_color="#0f5f9f")
    entry_hora_salida = create_input(form, "Hora de salida (HH:MM)", 2, 1, width=18, bg_color="#0f5f9f")
    set_entry_readonly(entry_fecha, datetime.now().strftime("%Y-%m-%d"))
    entry_hora_entrada.configure(state="readonly")
    entry_hora_salida.configure(state="readonly")

    botones = tk.Frame(panel_form, bg="#0f5f9f")
    botones.pack(fill="x", padx=18, pady=(8, 18))

    frame_boton_salida_dinamico = tk.Frame(panel_form, bg="#0f5f9f")
    frame_boton_salida_dinamico.pack(fill="x", padx=18, pady=(0, 18))

    panel_tabla = tk.Frame(body, bg=WHITE, highlightthickness=1, highlightbackground="#c7dcff")
    panel_tabla.grid(row=0, column=1, sticky="nsew", padx=(0, 28), pady=24)

    tk.Frame(panel_tabla, bg=AZUL, height=10).pack(fill="x")
    tk.Label(panel_tabla, text=f"Asistencias registradas - {modulo}", font=("Segoe UI", 22, "bold"), fg=TEXT_DARK, bg=WHITE).pack(anchor="w", padx=18, pady=(18, 4))
    tk.Label(panel_tabla, text="Busca una persona. Si tiene entrada sin salida, aparecerá el botón para marcar su salida.", font=FONT_SUBTITLE, fg=TEXT_MID, bg=WHITE).pack(anchor="w", padx=18, pady=(0, 10))

    filtro_frame = tk.Frame(panel_tabla, bg=WHITE)
    filtro_frame.pack(fill="x", padx=18, pady=(0, 10))

    tk.Label(filtro_frame, text="Buscar", font=("Segoe UI", 10, "bold"), fg=TEXT_MID, bg=WHITE).pack(side="left", padx=(0, 8))
    entry_busqueda = ttk.Entry(filtro_frame, style="Modern.TEntry")
    entry_busqueda.pack(side="left", fill="x", expand=True)

    cols = ("nombre", "fecha", "entrada", "salida", "capturo", "accion")
    tabla = ttk.Treeview(panel_tabla, columns=cols, show="headings", style="Modern.Treeview", height=18)
    for col, txt, ancho in [
        ("nombre", "Nombre", 240),
        ("fecha", "Fecha", 110),
        ("entrada", "Entrada", 90),
        ("salida", "Salida", 90),
        ("capturo", "Capturó", 110),
        ("accion", "Acción", 140),
    ]:
        tabla.heading(col, text=txt)
        tabla.column(col, width=ancho, anchor="center")

    scroll_tabla = ttk.Scrollbar(panel_tabla, orient="vertical", command=tabla.yview)
    tabla.configure(yscrollcommand=scroll_tabla.set)
    tabla.pack(side="left", fill="both", expand=True, padx=(18, 0), pady=(0, 18))
    scroll_tabla.pack(side="right", fill="y", padx=(0, 18), pady=(0, 18))

    asistencias_widgets[nombre_pantalla] = {
        "modulo": modulo,
        "combo_nombre": combo_nombre,
        "entry_fecha": entry_fecha,
        "entry_hora_entrada": entry_hora_entrada,
        "entry_hora_salida": entry_hora_salida,
        "entry_busqueda": entry_busqueda,
        "tabla": tabla,
        "frame_boton_salida_dinamico": frame_boton_salida_dinamico,
    }

    rounded_button(botones, "Hora entrada", lambda p=nombre_pantalla: autollenar_hora_entrada_actual(p), width=15, height=1).pack(side="left", padx=6)
    rounded_button(botones, "Guardar entrada", lambda p=nombre_pantalla: guardar_asistencia(p), width=15, height=1, bg=ACCENT).pack(side="left", padx=6)

    entry_busqueda.bind("<KeyRelease>", lambda event, p=nombre_pantalla: buscar_asistencia_y_mostrar_boton_salida(p))
    combo_nombre.bind("<<ComboboxSelected>>", lambda event, p=nombre_pantalla: limpiar_boton_salida_dinamico(p))
    tabla.bind("<ButtonRelease-1>", lambda event, p=nombre_pantalla: click_accion_salida_tabla(event, p))

def preparar_pantalla_asistencia(nombre_pantalla):
    widgets = asistencias_widgets[nombre_pantalla]
    modulo = widgets["modulo"]
    nombres = obtener_nombres_registrados_por_modulo(modulo)
    if not nombres:
        nombres = ["Sin registros disponibles"]

    widgets["combo_nombre"]["values"] = nombres
    widgets["combo_nombre"].current(0)
    set_entry_readonly(widgets["entry_fecha"], datetime.now().strftime("%Y-%m-%d"))
    limpiar_horas_asistencia(nombre_pantalla)
    limpiar_boton_salida_dinamico(nombre_pantalla)
    cargar_asistencias_tabla(nombre_pantalla)

def limpiar_horas_asistencia(nombre_pantalla):
    widgets = asistencias_widgets[nombre_pantalla]
    set_entry_readonly(widgets["entry_hora_entrada"], "")
    set_entry_readonly(widgets["entry_hora_salida"], "")

def limpiar_boton_salida_dinamico(nombre_pantalla):
    frame = asistencias_widgets[nombre_pantalla]["frame_boton_salida_dinamico"]
    for widget in frame.winfo_children():
        widget.destroy()

def obtener_nombre_asistencia(nombre_pantalla):
    nombre = asistencias_widgets[nombre_pantalla]["combo_nombre"].get().strip()
    return nombre if nombre != "Sin registros disponibles" else ""

def validar_hora(valor):
    try:
        datetime.strptime(valor, "%H:%M")
        return True
    except ValueError:
        return False

def validar_fecha(valor):
    try:
        datetime.strptime(valor, "%Y-%m-%d")
        return True
    except ValueError:
        return False

def guardar_asistencia(nombre_pantalla):
    if not tiene_permiso("asistencias") and not tiene_permiso("registrar"):
        messagebox.showerror("Acceso denegado", "No tienes permiso para registrar asistencias.")
        return

    widgets = asistencias_widgets[nombre_pantalla]
    nombre = obtener_nombre_asistencia(nombre_pantalla)
    fecha = widgets["entry_fecha"].get().strip()
    hora_entrada = widgets["entry_hora_entrada"].get().strip()
    modulo = widgets["modulo"]

    if not nombre:
        messagebox.showerror("Error", "Debes seleccionar un nombre registrado.")
        return

    sancion = sancion_activa_para(nombre, modulo)
    if sancion:
        vigencia = "Permanente" if sancion.get("permanente", "No") == "Sí" else f"{sancion.get('fecha_inicio', '')} a {sancion.get('fecha_fin', '')}"
        messagebox.showerror(
            "Usuario con sanción activa",
            f"{nombre} tiene una sanción activa.\nMotivo: {sancion.get('motivo', '')}.\nVigencia: {vigencia}."
        )
        return

    if not validar_fecha(fecha):
        messagebox.showerror("Error", "La fecha debe ir en formato AAAA-MM-DD.")
        return
    if not validar_hora(hora_entrada):
        messagebox.showerror("Error", "Primero captura la hora de entrada.")
        return

    datos = {
        "fecha_registro_sistema": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "nombre": nombre,
        "fecha": fecha,
        "hora_entrada": hora_entrada,
        "hora_salida": "",
        "modulo": modulo,
        "capturo": usuario_actual or "sistema"
    }

    escribir_csv(ARCHIVO_ASISTENCIAS, datos)
    messagebox.showinfo("Guardado", f"Entrada guardada correctamente para {nombre}.")
    limpiar_horas_asistencia(nombre_pantalla)
    cargar_asistencias_tabla(nombre_pantalla)
    buscar_asistencia_y_mostrar_boton_salida(nombre_pantalla)

def buscar_asistencia_y_mostrar_boton_salida(nombre_pantalla):
    widgets = asistencias_widgets[nombre_pantalla]
    filtro = widgets["entry_busqueda"].get().strip()
    modulo = widgets["modulo"]

    cargar_asistencias_tabla(nombre_pantalla, filtro)
    limpiar_boton_salida_dinamico(nombre_pantalla)

    if not filtro:
        return

    registros = leer_csv(ARCHIVO_ASISTENCIAS)
    coincidencias = []
    for fila in registros:
        if fila.get("modulo", "") != modulo:
            continue
        nombre = fila.get("nombre", "")
        if filtro.lower() in nombre.lower():
            coincidencias.append(fila)

    if not coincidencias:
        return

    ultima_sin_salida = None
    for fila in reversed(coincidencias):
        if fila.get("hora_entrada", "").strip() and not fila.get("hora_salida", "").strip():
            ultima_sin_salida = fila
            break

    if not ultima_sin_salida:
        return

    nombre = ultima_sin_salida.get("nombre", "")
    frame = widgets["frame_boton_salida_dinamico"]

    tk.Label(
        frame,
        text=f"Encontrado con entrada pendiente: {nombre}",
        font=("Segoe UI", 11, "bold"),
        fg=WHITE,
        bg="#0f5f9f"
    ).pack(anchor="w", padx=6, pady=(0, 6))

    rounded_button(
        frame,
        "Marcar hora de salida",
        lambda p=nombre_pantalla, n=nombre: registrar_salida_asistencia(p, n),
        width=22,
        height=1,
        bg="#facc15",
        fg=TEXT_DARK
    ).pack(anchor="w", padx=6)

def registrar_salida_asistencia(nombre_pantalla, nombre):
    if not tiene_permiso("asistencias") and not tiene_permiso("registrar"):
        messagebox.showerror("Acceso denegado", "No tienes permiso para registrar salidas.")
        return

    widgets = asistencias_widgets[nombre_pantalla]
    modulo = widgets["modulo"]
    registros = leer_csv(ARCHIVO_ASISTENCIAS)

    if not registros:
        messagebox.showerror("Error", "No hay asistencias registradas.")
        return

    actualizado = False
    hora_salida = datetime.now().strftime("%H:%M")

    for fila in reversed(registros):
        if (
            fila.get("modulo", "") == modulo
            and fila.get("nombre", "") == nombre
            and fila.get("hora_entrada", "").strip()
            and not fila.get("hora_salida", "").strip()
        ):
            fila["hora_salida"] = hora_salida
            actualizado = True
            break

    if not actualizado:
        messagebox.showerror("Error", "No se encontró una entrada pendiente de salida para esta persona.")
        return

    fieldnames = list(registros[0].keys())
    with open(ARCHIVO_ASISTENCIAS, "w", newline="", encoding="utf-8") as archivo:
        writer = csv.DictWriter(archivo, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(registros)

    set_entry_readonly(widgets["entry_hora_salida"], hora_salida)
    messagebox.showinfo("Salida registrada", f"Salida registrada para {nombre} a las {hora_salida}.")
    cargar_asistencias_tabla(nombre_pantalla, widgets["entry_busqueda"].get())
    limpiar_boton_salida_dinamico(nombre_pantalla)

def cargar_asistencias_tabla(nombre_pantalla, filtro=""):
    widgets = asistencias_widgets[nombre_pantalla]
    tabla = widgets["tabla"]
    modulo = widgets["modulo"]

    for item in tabla.get_children():
        tabla.delete(item)

    registros = leer_csv(ARCHIVO_ASISTENCIAS)
    registros = list(reversed(registros))

    filtro = filtro.strip().lower()
    for fila in registros:
        if fila.get("modulo", "") != modulo:
            continue

        texto = " ".join([
            fila.get("nombre", ""),
            fila.get("fecha", ""),
            fila.get("hora_entrada", ""),
            fila.get("hora_salida", ""),
            fila.get("capturo", "")
        ]).lower()

        if filtro and filtro not in texto:
            continue

        accion = ""
        if fila.get("hora_entrada", "").strip() and not fila.get("hora_salida", "").strip():
            accion = "Marcar salida"

        tabla.insert("", "end", values=(
            fila.get("nombre", ""),
            fila.get("fecha", ""),
            fila.get("hora_entrada", ""),
            fila.get("hora_salida", ""),
            fila.get("capturo", ""),
            accion
        ))


def click_accion_salida_tabla(event, nombre_pantalla):
    widgets = asistencias_widgets[nombre_pantalla]
    tabla = widgets["tabla"]

    region = tabla.identify("region", event.x, event.y)
    if region != "cell":
        return

    columna = tabla.identify_column(event.x)
    item = tabla.identify_row(event.y)

    if not item:
        return

    columnas = tabla["columns"]
    indice_columna = int(columna.replace("#", "")) - 1

    if indice_columna < 0 or indice_columna >= len(columnas):
        return

    nombre_columna = columnas[indice_columna]

    if nombre_columna != "accion":
        return

    valores = tabla.item(item, "values")
    if not valores:
        return

    nombre = valores[0]
    accion = valores[5] if len(valores) > 5 else ""

    if accion == "Marcar salida":
        registrar_salida_asistencia(nombre_pantalla, nombre)


def autollenar_hora_entrada_actual(nombre_pantalla):
    set_entry_readonly(asistencias_widgets[nombre_pantalla]["entry_hora_entrada"], datetime.now().strftime("%H:%M"))

for pantalla_asistencia, modulo_asistencia in MODULOS_ASISTENCIA.items():
    crear_pantalla_asistencia(pantalla_asistencia, modulo_asistencia)


# =========================
# PANTALLAS SANCIONES
# =========================
sanciones_widgets = {}

SANCIONES_PANTALLAS = {
    "sanciones": {"titulo": "Sanciones General", "modulo": None, "permiso": "sanciones"},
    "sanciones_adultos": {"titulo": "Sanciones Adultos", "modulo": "Adultos", "permiso": "sanciones_adultos"},
    "sanciones_ninos": {"titulo": "Sanciones Niños", "modulo": "Niños", "permiso": "sanciones_ninos"},
    "sanciones_rci": {"titulo": "Sanciones RCI", "modulo": "RCI", "permiso": "sanciones_rci"},
}


def obtener_usuarios_para_sanciones(modulo_filtro=None):
    nombres = []
    modulos = [modulo_filtro] if modulo_filtro else ["Adultos", "Niños", "RCI"]

    for modulo in modulos:
        for nombre in obtener_nombres_registrados_por_modulo(modulo):
            if modulo_filtro:
                nombres.append(nombre)
            else:
                nombres.append(f"{modulo} | {nombre}")

    return sorted(set(nombres), key=lambda x: x.lower())


def separar_modulo_nombre(valor, modulo_fijo=None):
    if modulo_fijo:
        return modulo_fijo, valor.strip()
    if " | " not in valor:
        return "", valor.strip()
    modulo, nombre = valor.split(" | ", 1)
    return modulo.strip(), nombre.strip()


def tiene_permiso_sanciones(nombre_pantalla):
    config = SANCIONES_PANTALLAS[nombre_pantalla]
    permiso = config["permiso"]

    if permiso == "sanciones":
        return rol_actual == "superadmin" and "sanciones" in permisos_actuales

    return permiso in permisos_actuales or (rol_actual == "superadmin" and "sanciones" in permisos_actuales)


def sancion_activa_para(nombre, modulo=None):
    hoy = datetime.now().date()
    for fila in leer_csv(ARCHIVO_SANCIONES):
        if fila.get("estado", "Activa") != "Activa":
            continue
        if fila.get("nombre", "").strip().lower() != nombre.strip().lower():
            continue
        if modulo and fila.get("modulo", "").strip() != modulo:
            continue

        permanente = fila.get("permanente", "No").strip()
        if permanente == "Sí":
            return fila

        fecha_inicio = fila.get("fecha_inicio", "").strip()
        fecha_fin = fila.get("fecha_fin", "").strip()
        try:
            inicio = datetime.strptime(fecha_inicio, "%Y-%m-%d").date()
            fin = datetime.strptime(fecha_fin, "%Y-%m-%d").date()
        except ValueError:
            continue

        if inicio <= hoy <= fin:
            return fila
    return None


def cargar_nombres_sanciones(nombre_pantalla):
    widgets = sanciones_widgets[nombre_pantalla]
    modulo_filtro = widgets["modulo_filtro"]
    nombres = obtener_usuarios_para_sanciones(modulo_filtro)

    if not nombres:
        nombres = ["Sin registros disponibles"]

    widgets["combo_usuario"]["values"] = nombres
    widgets["combo_usuario"].current(0)


def toggle_sancion_permanente(nombre_pantalla):
    widgets = sanciones_widgets[nombre_pantalla]
    if widgets["combo_permanente"].get() == "Sí":
        set_entry_readonly(widgets["entry_fin"], "")
    else:
        widgets["entry_fin"].configure(state="normal")


def limpiar_form_sancion(nombre_pantalla):
    widgets = sanciones_widgets[nombre_pantalla]
    cargar_nombres_sanciones(nombre_pantalla)
    widgets["entry_motivo"].delete(0, tk.END)
    widgets["entry_inicio"].delete(0, tk.END)
    widgets["entry_inicio"].insert(0, datetime.now().strftime("%Y-%m-%d"))
    widgets["entry_fin"].configure(state="normal")
    widgets["entry_fin"].delete(0, tk.END)
    widgets["combo_permanente"].current(0)
    widgets["combo_estado"].current(0)


def guardar_sancion(nombre_pantalla):
    if not tiene_permiso_sanciones(nombre_pantalla):
        messagebox.showerror("Acceso denegado", "No tienes permiso para registrar sanciones en esta área.")
        return

    widgets = sanciones_widgets[nombre_pantalla]
    modulo_filtro = widgets["modulo_filtro"]
    seleccionado = widgets["combo_usuario"].get().strip()

    if not seleccionado or seleccionado == "Sin registros disponibles":
        messagebox.showerror("Error", "Selecciona una persona registrada.")
        return

    modulo, nombre = separar_modulo_nombre(seleccionado, modulo_filtro)
    motivo = widgets["entry_motivo"].get().strip()
    fecha_inicio = widgets["entry_inicio"].get().strip()
    fecha_fin = widgets["entry_fin"].get().strip()
    permanente = widgets["combo_permanente"].get().strip()
    estado = widgets["combo_estado"].get().strip()

    if not motivo or not fecha_inicio:
        messagebox.showerror("Error", "Completa usuario, motivo y fecha de inicio.")
        return
    if not validar_fecha(fecha_inicio):
        messagebox.showerror("Error", "La fecha de inicio debe ir en formato AAAA-MM-DD.")
        return

    if permanente == "No":
        if not fecha_fin:
            messagebox.showerror("Error", "Captura la fecha final cuando la sanción no es permanente.")
            return
        if not validar_fecha(fecha_fin):
            messagebox.showerror("Error", "La fecha final debe ir en formato AAAA-MM-DD.")
            return
        if datetime.strptime(fecha_fin, "%Y-%m-%d") < datetime.strptime(fecha_inicio, "%Y-%m-%d"):
            messagebox.showerror("Error", "La fecha final no puede ser menor que la fecha de inicio.")
            return
    else:
        fecha_fin = ""

    datos = {
        "fecha_registro_sistema": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "modulo": modulo,
        "nombre": nombre,
        "motivo": motivo,
        "fecha_inicio": fecha_inicio,
        "fecha_fin": fecha_fin,
        "permanente": permanente,
        "estado": estado,
        "capturo": usuario_actual or "sistema"
    }

    escribir_csv(ARCHIVO_SANCIONES, datos)
    messagebox.showinfo("Guardado", f"Sanción registrada para {nombre}.")
    limpiar_form_sancion(nombre_pantalla)
    cargar_sanciones_tabla(nombre_pantalla)


def cargar_sanciones_tabla(nombre_pantalla, filtro=""):
    widgets = sanciones_widgets[nombre_pantalla]
    tabla = widgets["tabla"]
    modulo_filtro = widgets["modulo_filtro"]

    for item in tabla.get_children():
        tabla.delete(item)

    filtro = filtro.strip().lower()
    registros = list(reversed(leer_csv(ARCHIVO_SANCIONES)))

    for fila in registros:
        if modulo_filtro and fila.get("modulo", "") != modulo_filtro:
            continue

        texto = " ".join([
            fila.get("modulo", ""),
            fila.get("nombre", ""),
            fila.get("permanente", ""),
            fila.get("estado", ""),
            fila.get("motivo", "")
        ]).lower()

        if filtro and filtro not in texto:
            continue

        fin = "Permanente" if fila.get("permanente", "No") == "Sí" else fila.get("fecha_fin", "")
        tabla.insert("", "end", values=(
            fila.get("modulo", ""),
            fila.get("nombre", ""),
            fila.get("motivo", ""),
            fila.get("fecha_inicio", ""),
            fin,
            fila.get("permanente", ""),
            fila.get("estado", ""),
            fila.get("capturo", "")
        ))


def preparar_pantalla_sanciones(nombre_pantalla):
    if not tiene_permiso_sanciones(nombre_pantalla):
        messagebox.showerror("Acceso denegado", "No tienes permiso para entrar a esta interfaz.")
        return

    cargar_nombres_sanciones(nombre_pantalla)
    cargar_sanciones_tabla(nombre_pantalla)


def crear_pantalla_sanciones(nombre_pantalla, titulo, modulo_filtro=None):
    frame = tk.Frame(main_container, bg=BG)
    pantallas[nombre_pantalla] = frame

    create_header(frame, titulo, show_back=True, back_command=lambda: mostrar_pantalla("menu"))

    body_outer = tk.Frame(frame, bg=BG)
    body_outer.pack(fill="both", expand=True)

    body_canvas = tk.Canvas(body_outer, bg=BG, highlightthickness=0)
    body_scroll = ttk.Scrollbar(body_outer, orient="vertical", command=body_canvas.yview, style="Modern.Vertical.TScrollbar")
    body = tk.Frame(body_canvas, bg=BG)
    body_window = body_canvas.create_window((0, 0), window=body, anchor="nw")

    body.bind("<Configure>", lambda event: body_canvas.configure(scrollregion=body_canvas.bbox("all")))
    body_canvas.bind("<Configure>", lambda event: body_canvas.itemconfig(body_window, width=event.width))
    body_canvas.configure(yscrollcommand=body_scroll.set)
    body_canvas.pack(side="left", fill="both", expand=True)
    body_scroll.pack(side="right", fill="y")
    activar_scroll_mousewheel(body_canvas)

    body.grid_columnconfigure(0, weight=4, minsize=580)
    body.grid_columnconfigure(1, weight=5, minsize=620)
    body.grid_rowconfigure(0, weight=1)

    panel_form = tk.Frame(body, bg="#0f5f9f", highlightthickness=2, highlightbackground="#55dfff")
    panel_form.grid(row=0, column=0, sticky="nsew", padx=(28, 14), pady=24)
    tk.Frame(panel_form, bg="#5fe3ff", height=10).pack(fill="x")
    tk.Label(panel_form, text="Registrar sanción", font=FONT_TITLE, fg=TEXT_LIGHT, bg="#0f5f9f").pack(anchor="w", padx=28, pady=(20, 4))

    descripcion_area = "todas las áreas" if modulo_filtro is None else f"el área {modulo_filtro}"
    tk.Label(
        panel_form,
        text=f"Interfaz para {descripcion_area}. Selecciona una persona registrada, escribe el motivo e indica si será permanente.",
        font=FONT_SUBTITLE,
        fg="#dbeafe",
        bg="#0f5f9f",
        wraplength=520,
        justify="left"
    ).pack(anchor="w", padx=28, pady=(0, 18))

    form = tk.Frame(panel_form, bg="#0f5f9f")
    form.pack(fill="x", expand=True, padx=28, pady=(10, 6))
    for c in range(2):
        form.grid_columnconfigure(c, weight=1, minsize=250)

    combo_usuario = create_combo(form, "Usuario registrado", 0, 0, ["Cargando..."], width=42, bg_color="#0f5f9f")
    combo_usuario.grid_configure(columnspan=2, sticky="ew")
    entry_motivo = create_input(form, "Motivo", 2, 0, width=58, bg_color="#0f5f9f")
    entry_motivo.grid_configure(columnspan=2, sticky="ew")
    entry_inicio = create_input(form, "Fecha inicio", 4, 0, width=24, bg_color="#0f5f9f")
    entry_fin = create_input(form, "Fecha final", 4, 1, width=24, bg_color="#0f5f9f")
    combo_permanente = create_combo(form, "¿Es permanente?", 6, 0, ["No", "Sí"], width=24, bg_color="#0f5f9f")
    combo_estado = create_combo(form, "Estado", 6, 1, ["Activa", "Cumplida", "Cancelada"], width=24, bg_color="#0f5f9f")

    botones = tk.Frame(panel_form, bg="#0f5f9f")
    botones.pack(fill="x", padx=28, pady=(22, 22))
    rounded_button(botones, "Guardar sanción", lambda p=nombre_pantalla: guardar_sancion(p), width=18, height=2, bg=ACCENT).pack(side="left", padx=(0, 12))
    rounded_button(botones, "Limpiar", lambda p=nombre_pantalla: limpiar_form_sancion(p), width=14, height=2, bg="#93c5fd").pack(side="left", padx=12)

    panel_tabla = tk.Frame(body, bg=WHITE, highlightthickness=1, highlightbackground="#c7dcff")
    panel_tabla.grid(row=0, column=1, sticky="nsew", padx=(0, 28), pady=24)
    tk.Frame(panel_tabla, bg=AZUL, height=10).pack(fill="x")
    tk.Label(panel_tabla, text=f"Historial de sanciones - {titulo.replace('Sanciones ', '')}", font=("Segoe UI", 22, "bold"), fg=TEXT_DARK, bg=WHITE).pack(anchor="w", padx=18, pady=(18, 4))
    tk.Label(panel_tabla, text="Las sanciones activas impiden registrar asistencia mientras estén vigentes.", font=FONT_SUBTITLE, fg=TEXT_MID, bg=WHITE).pack(anchor="w", padx=18, pady=(0, 10))

    filtro_frame = tk.Frame(panel_tabla, bg=WHITE)
    filtro_frame.pack(fill="x", padx=18, pady=(0, 10))
    tk.Label(filtro_frame, text="Buscar", font=("Segoe UI", 10, "bold"), fg=TEXT_MID, bg=WHITE).pack(side="left", padx=(0, 8))
    entry_busqueda = ttk.Entry(filtro_frame, style="Modern.TEntry")
    entry_busqueda.pack(side="left", fill="x", expand=True)

    cols = ("modulo", "nombre", "motivo", "inicio", "fin", "permanente", "estado", "capturo")
    tabla = ttk.Treeview(panel_tabla, columns=cols, show="headings", style="Modern.Treeview", height=18)
    for col, txt, ancho in [
        ("modulo", "Módulo", 90), ("nombre", "Nombre", 190), ("motivo", "Motivo", 220),
        ("inicio", "Inicio", 90), ("fin", "Fin", 110), ("permanente", "Permanente", 100),
        ("estado", "Estado", 90), ("capturo", "Capturó", 100)
    ]:
        tabla.heading(col, text=txt)
        tabla.column(col, width=ancho, anchor="center")

    scroll_tabla = ttk.Scrollbar(panel_tabla, orient="vertical", command=tabla.yview)
    tabla.configure(yscrollcommand=scroll_tabla.set)
    tabla.pack(side="left", fill="both", expand=True, padx=(18, 0), pady=(0, 18))
    scroll_tabla.pack(side="right", fill="y", padx=(0, 18), pady=(0, 18))

    sanciones_widgets[nombre_pantalla] = {
        "modulo_filtro": modulo_filtro,
        "combo_usuario": combo_usuario,
        "entry_inicio": entry_inicio,
        "entry_fin": entry_fin,
        "entry_motivo": entry_motivo,
        "combo_permanente": combo_permanente,
        "combo_estado": combo_estado,
        "entry_busqueda": entry_busqueda,
        "tabla": tabla,
    }

    combo_permanente.bind("<<ComboboxSelected>>", lambda event, p=nombre_pantalla: toggle_sancion_permanente(p))
    entry_busqueda.bind("<KeyRelease>", lambda event, p=nombre_pantalla: cargar_sanciones_tabla(p, entry_busqueda.get()))
    limpiar_form_sancion(nombre_pantalla)


for pantalla_sancion, config_sancion in SANCIONES_PANTALLAS.items():
    crear_pantalla_sanciones(
        pantalla_sancion,
        config_sancion["titulo"],
        config_sancion["modulo"]
    )

# =========================
# INICIO
# =========================
mostrar_pantalla("login")
root.mainloop()