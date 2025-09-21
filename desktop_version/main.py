import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import datetime
import hashlib
import os

class LoginWindow:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Organizador de Tareas - Login")
        self.root.geometry("450x550")
        self.root.configure(bg='#b8e6d3')
        self.root.resizable(False, False)
        
        # Centrar ventana
        self.center_window()
        
        # Inicializar base de datos
        self.init_database()
        
        # Crear interfaz
        self.create_login_interface()
        
        self.user_id = None
    
    def center_window(self):
        """Centrar ventana en la pantalla"""
        self.root.update_idletasks()
        x = (self.root.winfo_screenwidth() // 2) - (450 // 2)
        y = (self.root.winfo_screenheight() // 2) - (550 // 2)
        self.root.geometry(f"450x550+{x}+{y}")
    
    def init_database(self):
        """Inicializar base de datos con usuarios"""
        self.conn = sqlite3.connect('tareas_desktop.db')
        self.cursor = self.conn.cursor()
        
        # Crear tabla usuarios
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS usuarios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Crear tabla tareas con usuario
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS tareas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                titulo TEXT NOT NULL,
                descripcion TEXT,
                completada BOOLEAN DEFAULT 0,
                fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                usuario_id INTEGER,
                FOREIGN KEY (usuario_id) REFERENCES usuarios (id)
            )
        ''')
        
        # Crear tabla tareas eliminadas
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS tareas_eliminadas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                titulo TEXT NOT NULL,
                descripcion TEXT,
                fecha_creacion TIMESTAMP,
                fecha_completada TIMESTAMP,
                fecha_eliminacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                motivo_eliminacion TEXT,
                usuario_id INTEGER,
                FOREIGN KEY (usuario_id) REFERENCES usuarios (id)
            )
        ''')
        
        self.conn.commit()
    
    def create_login_interface(self):
        """Crear interfaz de login similar a la web"""
        # Contenedor principal con fondo degradado simulado
        main_frame = tk.Frame(self.root, bg='#b8e6d3')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=40, pady=50)
        
        # Contenedor blanco central con bordes redondeados simulados
        login_container = tk.Frame(main_frame, bg='white', relief='flat')
        login_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Espaciado superior pequeño
        tk.Frame(login_container, bg='white', height=25).pack()
        
        # Título con emoji
        title_frame = tk.Frame(login_container, bg='white')
        title_frame.pack(pady=(10, 25))
        
        title_label = tk.Label(title_frame, 
                              text="🔐 Iniciar Sesión", 
                              font=('Segoe UI', 20, 'bold'),
                              bg='white', 
                              fg='#1a7a5c')
        title_label.pack()
        
        # Frame para los campos
        fields_frame = tk.Frame(login_container, bg='white')
        fields_frame.pack(fill=tk.X, padx=40, pady=10)
        
        # Campo Usuario
        user_label = tk.Label(fields_frame, 
                             text="Usuario:", 
                             font=('Segoe UI', 12, 'bold'),
                             bg='white', 
                             fg='#1a7a5c')
        user_label.pack(anchor=tk.W, pady=(0, 5))
        
        self.username_entry = tk.Entry(fields_frame, 
                                      font=('Segoe UI', 12),
                                      relief='solid',
                                      bd=1,
                                      bg='#f8f9fa',
                                      fg='#333')
        self.username_entry.pack(fill=tk.X, ipady=10, pady=(0, 15))
        
        # Campo Contraseña
        pass_label = tk.Label(fields_frame, 
                             text="Contraseña:", 
                             font=('Segoe UI', 12, 'bold'),
                             bg='white', 
                             fg='#1a7a5c')
        pass_label.pack(anchor=tk.W, pady=(0, 5))
        
        self.password_entry = tk.Entry(fields_frame, 
                                      font=('Segoe UI', 12),
                                      relief='solid',
                                      bd=1,
                                      bg='#f8f9fa',
                                      fg='#333',
                                      show='*')
        self.password_entry.pack(fill=tk.X, ipady=10, pady=(0, 20))
        
        # Botón de login
        login_btn = tk.Button(fields_frame, 
                             text="Iniciar Sesión",
                             font=('Segoe UI', 14, 'bold'),
                             bg='#26d0ce', 
                             fg='white',
                             relief='flat',
                             cursor='hand2',
                             command=self.login)
        login_btn.pack(fill=tk.X, ipady=10, pady=(0, 15))
        
        # Enlace de registro - CORREGIDO
        register_frame = tk.Frame(fields_frame, bg='white')
        register_frame.pack(fill=tk.X, pady=(0, 10))
        
        no_account_label = tk.Label(register_frame, 
                                   text="¿No tienes cuenta? ", 
                                   font=('Segoe UI', 11),
                                   bg='white', 
                                   fg='#666')
        no_account_label.pack(side=tk.LEFT)
        
        register_link = tk.Label(register_frame, 
                                text="Regístrate aquí", 
                                font=('Segoe UI', 11, 'bold', 'underline'),
                                bg='white', 
                                fg='#26d0ce',
                                cursor='hand2')
        register_link.pack(side=tk.LEFT)
        register_link.bind("<Button-1>", lambda e: self.show_register())
        register_link.bind("<Enter>", lambda e: register_link.configure(fg='#1a7a5c'))
        register_link.bind("<Leave>", lambda e: register_link.configure(fg='#26d0ce'))
        
        # Espaciado inferior aumentado
        tk.Frame(login_container, bg='white', height=40).pack()
        
        # Bind Enter para login
        self.root.bind('<Return>', lambda e: self.login())
        
        # Focus en username
        self.username_entry.focus_set()
    
    def show_register(self):
        """Mostrar ventana de registro"""
        self.root.destroy()
        register_window = RegisterWindow()
        register_window.run()
    
    def login(self):
        """Procesar login"""
        username = self.username_entry.get().strip()
        password = self.password_entry.get()
        
        if not username or not password:
            messagebox.showerror("Error", "Por favor complete todos los campos")
            return
        
        # Hash de la contraseña
        password_hash = hashlib.sha256(password.encode()).hexdigest()
        
        # Verificar credenciales
        self.cursor.execute('SELECT id FROM usuarios WHERE username = ? AND password = ?', 
                           (username, password_hash))
        user = self.cursor.fetchone()
        
        if user:
            self.user_id = user[0]
            self.root.destroy()
            # Abrir aplicación principal
            main_app = OrganizadorTareas(self.user_id, username)
            main_app.run()
        else:
            messagebox.showerror("Error", "Usuario o contraseña incorrectos")
    
    def run(self):
        """Ejecutar ventana de login"""
        self.root.mainloop()

class RegisterWindow:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Organizador de Tareas - Registro")
        self.root.geometry("450x650")
        self.root.configure(bg='#b8e6d3')
        self.root.resizable(False, False)
        
        # Centrar ventana
        self.center_window()
        
        # Inicializar base de datos
        self.conn = sqlite3.connect('tareas_desktop.db')
        self.cursor = self.conn.cursor()
        
        # Crear interfaz
        self.create_register_interface()
    
    def center_window(self):
        """Centrar ventana en la pantalla"""
        self.root.update_idletasks()
        x = (self.root.winfo_screenwidth() // 2) - (450 // 2)
        y = (self.root.winfo_screenheight() // 2) - (650 // 2)
        self.root.geometry(f"450x650+{x}+{y}")
    
    def create_register_interface(self):
        """Crear interfaz de registro"""
        # Contenedor principal - reducido padding
        main_frame = tk.Frame(self.root, bg='#b8e6d3')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=30, pady=15)
        
        # Contenedor blanco central
        register_container = tk.Frame(main_frame, bg='white', relief='flat')
        register_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=15)
        
        # Espaciado superior reducido
        tk.Frame(register_container, bg='white', height=15).pack()
        
        # Título
        title_frame = tk.Frame(register_container, bg='white')
        title_frame.pack(pady=(10, 15))
        
        title_label = tk.Label(title_frame, 
                              text="📝 Crear Cuenta", 
                              font=('Segoe UI', 20, 'bold'),
                              bg='white', 
                              fg='#1a7a5c')
        title_label.pack()
        
        # Frame para los campos
        fields_frame = tk.Frame(register_container, bg='white')
        fields_frame.pack(fill=tk.X, padx=30, pady=10)
        
        # Campo Usuario
        user_label = tk.Label(fields_frame, 
                             text="Usuario:", 
                             font=('Segoe UI', 12, 'bold'),
                             bg='white', 
                             fg='#1a7a5c')
        user_label.pack(anchor=tk.W, pady=(0, 5))
        
        self.username_entry = tk.Entry(fields_frame, 
                                      font=('Segoe UI', 12),
                                      relief='solid',
                                      bd=1,
                                      bg='#f8f9fa',
                                      fg='#333')
        self.username_entry.pack(fill=tk.X, ipady=10, pady=(0, 15))
        
        # Campo Contraseña
        pass_label = tk.Label(fields_frame, 
                             text="Contraseña:", 
                             font=('Segoe UI', 12, 'bold'),
                             bg='white', 
                             fg='#1a7a5c')
        pass_label.pack(anchor=tk.W, pady=(0, 5))
        
        self.password_entry = tk.Entry(fields_frame, 
                                      font=('Segoe UI', 12),
                                      relief='solid',
                                      bd=1,
                                      bg='#f8f9fa',
                                      fg='#333',
                                      show='*')
        self.password_entry.pack(fill=tk.X, ipady=10, pady=(0, 15))
        
        # Campo Confirmar Contraseña
        confirm_label = tk.Label(fields_frame, 
                                text="Confirmar Contraseña:", 
                                font=('Segoe UI', 12, 'bold'),
                                bg='white', 
                                fg='#1a7a5c')
        confirm_label.pack(anchor=tk.W, pady=(0, 5))
        
        self.confirm_entry = tk.Entry(fields_frame, 
                                     font=('Segoe UI', 12),
                                     relief='solid',
                                     bd=1,
                                     bg='#f8f9fa',
                                     fg='#333',
                                     show='*')
        self.confirm_entry.pack(fill=tk.X, ipady=10, pady=(0, 20))
        
        # Botón de registro
        register_btn = tk.Button(fields_frame, 
                                text="Crear Cuenta",
                                font=('Segoe UI', 14, 'bold'),
                                bg='#26d0ce', 
                                fg='white',
                                relief='flat',
                                cursor='hand2',
                                command=self.register)
        register_btn.pack(fill=tk.X, ipady=10, pady=(0, 20))
        
        # Enlace de login - CORREGIDO
        login_frame = tk.Frame(fields_frame, bg='white')
        login_frame.pack(fill=tk.X, pady=(0, 15))
        
        have_account_label = tk.Label(login_frame, 
                                     text="¿Ya tienes cuenta? ", 
                                     font=('Segoe UI', 11),
                                     bg='white', 
                                     fg='#666')
        have_account_label.pack(side=tk.LEFT)
        
        login_link = tk.Label(login_frame, 
                             text="Inicia sesión aquí", 
                             font=('Segoe UI', 11, 'bold', 'underline'),
                             bg='white', 
                             fg='#26d0ce',
                             cursor='hand2')
        login_link.pack(side=tk.LEFT)
        login_link.bind("<Button-1>", lambda e: self.show_login())
        login_link.bind("<Enter>", lambda e: login_link.configure(fg='#1a7a5c'))
        login_link.bind("<Leave>", lambda e: login_link.configure(fg='#26d0ce'))
        
        # Espaciado inferior
        tk.Frame(register_container, bg='white', height=25).pack()
        
        # Bind Enter para registro
        self.root.bind('<Return>', lambda e: self.register())
        
        # Focus en username
        self.username_entry.focus_set()
    
    def show_login(self):
        """Volver a login"""
        self.root.destroy()
        login_window = LoginWindow()
        login_window.run()
    
    def register(self):
        """Procesar registro"""
        username = self.username_entry.get().strip()
        password = self.password_entry.get()
        confirm = self.confirm_entry.get()
        
        if not username or not password or not confirm:
            messagebox.showerror("Error", "Por favor complete todos los campos")
            return
        
        if password != confirm:
            messagebox.showerror("Error", "Las contraseñas no coinciden")
            return
        
        if len(password) < 4:
            messagebox.showerror("Error", "La contraseña debe tener al menos 4 caracteres")
            return
        
        # Verificar si el usuario ya existe
        self.cursor.execute('SELECT id FROM usuarios WHERE username = ?', (username,))
        if self.cursor.fetchone():
            messagebox.showerror("Error", "El usuario ya existe")
            return
        
        # Hash de la contraseña
        password_hash = hashlib.sha256(password.encode()).hexdigest()
        
        try:
            # Crear usuario
            self.cursor.execute('INSERT INTO usuarios (username, password) VALUES (?, ?)', 
                               (username, password_hash))
            self.conn.commit()
            
            messagebox.showinfo("Éxito", "Cuenta creada correctamente")
            
            # Obtener ID del usuario creado
            user_id = self.cursor.lastrowid
            
            self.root.destroy()
            # Abrir aplicación principal
            main_app = OrganizadorTareas(user_id, username)
            main_app.run()
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al crear cuenta: {e}")
    
    def run(self):
        """Ejecutar ventana de registro"""
        self.root.mainloop()

class OrganizadorTareas:
    def __init__(self, user_id, username):
        self.user_id = user_id
        self.username = username
        self.filter_mode = "todas"  # todas, pendientes, completadas
        self.root = tk.Tk()
        self.root.title(f"Organizador de Tareas - {username}")
        self.root.geometry("1200x800")
        self.root.configure(bg='#e8f5f1')
        
        # Inicializar base de datos
        self.conn = sqlite3.connect('tareas_desktop.db')
        self.cursor = self.conn.cursor()
        
        # Crear interfaz
        self.create_widgets()
        
        # Cargar tareas
        self.refresh_tasks()
        
        # Configurar cierre de ventana
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
    
    def create_widgets(self):
        """Crear la interfaz principal similar a la web"""
        # Frame principal
        main_frame = tk.Frame(self.root, bg='#e8f5f1', padx=30, pady=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Header con info de usuario y logout
        header_frame = tk.Frame(main_frame, bg='#e8f5f1')
        header_frame.pack(fill=tk.X, pady=(0, 20))
        
        user_info = tk.Label(header_frame, 
                            text=f"Bienvenido, {self.username}", 
                            font=('Segoe UI', 12),
                            bg='#e8f5f1', 
                            fg='#1a7a5c')
        user_info.pack(side=tk.LEFT)
        
        logout_btn = tk.Button(header_frame, 
                              text="Cerrar Sesión",
                              font=('Segoe UI', 10, 'bold'),
                              bg='#6c757d', 
                              fg='white',
                              relief='flat',
                              padx=15, 
                              pady=8,
                              cursor='hand2',
                              command=self.logout)
        logout_btn.pack(side=tk.RIGHT)
        
        # Título principal
        title_label = tk.Label(main_frame, 
                              text="📝 Mis Tareas", 
                              font=('Segoe UI', 24, 'bold'),
                              bg='#e8f5f1', 
                              fg='#1a7a5c')
        title_label.pack(pady=(0, 20))
        
        # Botones principales
        main_buttons_frame = tk.Frame(main_frame, bg='#e8f5f1')
        main_buttons_frame.pack(pady=(0, 15))
        
        btn_add = tk.Button(main_buttons_frame, 
                           text="➕ Agregar Nueva Tarea",
                           font=('Segoe UI', 12, 'bold'),
                           bg='#26d0ce', 
                           fg='white',
                           relief='flat',
                           padx=25, 
                           pady=12,
                           cursor='hand2',
                           command=self.add_task)
        btn_add.pack(side=tk.LEFT, padx=(0, 15))
        
        btn_deleted = tk.Button(main_buttons_frame, 
                               text="📋 Tareas Eliminadas",
                               font=('Segoe UI', 12, 'bold'),
                               bg='#74b9ff', 
                               fg='white',
                               relief='flat',
                               padx=25, 
                               pady=12,
                               cursor='hand2',
                               command=self.show_deleted_tasks)
        btn_deleted.pack(side=tk.LEFT)
        
        # NUEVO: Botones de filtro
        filter_frame = tk.Frame(main_frame, bg='#e8f5f1')
        filter_frame.pack(pady=(0, 20))
        
        filter_label = tk.Label(filter_frame, 
                               text="Filtrar:", 
                               font=('Segoe UI', 12, 'bold'),
                               bg='#e8f5f1', 
                               fg='#1a7a5c')
        filter_label.pack(side=tk.LEFT, padx=(0, 10))
        
        btn_all = tk.Button(filter_frame, 
                           text="Todas",
                           font=('Segoe UI', 10, 'bold'),
                           bg='#00b894', 
                           fg='white',
                           relief='flat',
                           padx=20, 
                           pady=8,
                           cursor='hand2',
                           command=lambda: self.set_filter("todas"))
        btn_all.pack(side=tk.LEFT, padx=(0, 5))
        
        btn_pending = tk.Button(filter_frame, 
                               text="Pendientes",
                               font=('Segoe UI', 10, 'bold'),
                               bg='#fdcb6e', 
                               fg='white',
                               relief='flat',
                               padx=20, 
                               pady=8,
                               cursor='hand2',
                               command=lambda: self.set_filter("pendientes"))
        btn_pending.pack(side=tk.LEFT, padx=(0, 5))
        
        btn_completed = tk.Button(filter_frame, 
                                 text="Completadas",
                                 font=('Segoe UI', 10, 'bold'),
                                 bg='#74b9ff', 
                                 fg='white',
                                 relief='flat',
                                 padx=20, 
                                 pady=8,
                                 cursor='hand2',
                                 command=lambda: self.set_filter("completadas"))
        btn_completed.pack(side=tk.LEFT)
        
        # Frame contenedor principal para las tareas
        self.tasks_container = tk.Frame(main_frame, bg='#e8f5f1')
        self.tasks_container.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # Canvas y scrollbar para el scroll de tareas
        self.canvas = tk.Canvas(self.tasks_container, bg='#e8f5f1', highlightthickness=0)
        self.scrollbar = ttk.Scrollbar(self.tasks_container, orient="vertical", command=self.canvas.yview)
        self.scrollable_frame = tk.Frame(self.canvas, bg='#e8f5f1')
        
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )
        
        self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        
        # Configurar scroll con mouse
        def _on_mousewheel(event):
            self.canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        self.canvas.bind("<MouseWheel>", _on_mousewheel)
        
        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")
        
        # Etiqueta de ayuda
        help_label = tk.Label(main_frame, 
                             text="💡 Haz clic en los botones para gestionar tus tareas",
                             font=('Segoe UI', 10),
                             bg='#e8f5f1', 
                             fg='#636e72')
        help_label.pack(pady=(15, 0))
    
    def set_filter(self, filter_mode):
        """Cambiar filtro de tareas"""
        self.filter_mode = filter_mode
        self.refresh_tasks()
    
    def create_task_card(self, task_data, row, col):
        """Crear tarjeta de tarea individual en grid layout"""
        task_id, titulo, descripcion, completada, fecha_creacion = task_data
        
        # Card principal con ancho fijo
        card = tk.Frame(self.scrollable_frame, bg='white', relief='solid', bd=1, width=350, height=200)
        card.grid(row=row, column=col, padx=10, pady=5, sticky="nw")
        card.grid_propagate(False)  # Mantener tamaño fijo
        
        # Línea superior de color
        top_line = tk.Frame(card, bg='#26d0ce' if not completada else '#00b894', height=4)
        top_line.pack(fill=tk.X)
        
        # Contenido de la tarjeta
        content_frame = tk.Frame(card, bg='white')
        content_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=10)
        
        # Título
        title_label = tk.Label(content_frame, 
                              text=titulo,
                              font=('Segoe UI', 14, 'bold'),
                              bg='white',
                              fg='#1a7a5c',
                              anchor='w',
                              wraplength=320)
        title_label.pack(fill=tk.X, pady=(0, 8))
        
        # Descripción (si existe) - limitada
        if descripcion:
            desc_text = descripcion[:80] + "..." if len(descripcion) > 80 else descripcion
            desc_label = tk.Label(content_frame,
                                 text=desc_text,
                                 font=('Segoe UI', 10),
                                 bg='white',
                                 fg='#636e72',
                                 anchor='w',
                                 wraplength=320,
                                 justify='left')
            desc_label.pack(fill=tk.X, pady=(0, 8))
        
        # Fecha
        try:
            fecha_obj = datetime.strptime(fecha_creacion, '%Y-%m-%d %H:%M:%S')
            fecha_formatted = fecha_obj.strftime('%d/%m/%Y')
        except:
            fecha_formatted = str(fecha_creacion)
        
        fecha_label = tk.Label(content_frame,
                              text=f"Creada: {fecha_formatted}",
                              font=('Segoe UI', 9),
                              bg='white',
                              fg='#74b9ff',
                              anchor='w')
        fecha_label.pack(fill=tk.X, pady=(0, 10))
        
        # Frame para checkbox y botones
        actions_frame = tk.Frame(content_frame, bg='white')
        actions_frame.pack(fill=tk.X, side=tk.BOTTOM)
        
        # Checkbox de completada - CORREGIDO para que se marque
        checkbox_frame = tk.Frame(actions_frame, bg='white')
        checkbox_frame.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        # Variable para el checkbox
        self.checkbox_vars = getattr(self, 'checkbox_vars', {})
        var = tk.BooleanVar(value=bool(completada))
        self.checkbox_vars[task_id] = var
        
        checkbox = tk.Checkbutton(checkbox_frame,
                                 text="Completada",
                                 variable=var,
                                 font=('Segoe UI', 10, 'bold'),
                                 bg='white',
                                 fg='#1a7a5c',
                                 selectcolor='white',
                                 command=lambda: self.toggle_task_complete(task_id))
        checkbox.pack(anchor='w')
        
        # Botón Eliminar - SOLO VISIBLE SI ESTÁ COMPLETADA
        if completada:
            btn_delete = tk.Button(actions_frame,
                                  text="🗑️",
                                  font=('Segoe UI', 12),
                                  bg='#ff6b6b',
                                  fg='white',
                                  relief='flat',
                                  width=3,
                                  height=1,
                                  cursor='hand2',
                                  command=lambda: self.delete_task_by_id(task_id))
            btn_delete.pack(side=tk.RIGHT)
        
        # Si está completada, agregar estilo tachado
        if completada:
            title_label.configure(fg='#636e72')
            # Crear efecto tachado
            title_label.configure(font=('Segoe UI', 14, 'bold', 'overstrike'))
    
    def show_deleted_tasks(self):
        """Mostrar ventana de tareas eliminadas con el mismo formato que la principal"""
        # Crear ventana de tareas eliminadas
        deleted_window = tk.Toplevel(self.root)
        deleted_window.title("Tareas Eliminadas")
        deleted_window.geometry("1200x800")
        deleted_window.configure(bg='#e8f5f1')
        deleted_window.transient(self.root)
        deleted_window.grab_set()
        
        # Centrar ventana
        x = (deleted_window.winfo_screenwidth() // 2) - (1200 // 2)
        y = (deleted_window.winfo_screenheight() // 2) - (800 // 2)
        deleted_window.geometry(f"1200x800+{x}+{y}")
        
        # Frame principal
        main_frame = tk.Frame(deleted_window, bg='#e8f5f1', padx=30, pady=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Título
        title_label = tk.Label(main_frame, 
                              text="📋 Tareas Eliminadas", 
                              font=('Segoe UI', 24, 'bold'),
                              bg='#e8f5f1', 
                              fg='#1a7a5c')
        title_label.pack(pady=(0, 20))
        
        # Frame contenedor para las tareas eliminadas
        deleted_tasks_container = tk.Frame(main_frame, bg='#e8f5f1')
        deleted_tasks_container.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # Canvas y scrollbar para el scroll de tareas eliminadas
        deleted_canvas = tk.Canvas(deleted_tasks_container, bg='#e8f5f1', highlightthickness=0)
        deleted_scrollbar = ttk.Scrollbar(deleted_tasks_container, orient="vertical", command=deleted_canvas.yview)
        deleted_scrollable_frame = tk.Frame(deleted_canvas, bg='#e8f5f1')
        
        deleted_scrollable_frame.bind(
            "<Configure>",
            lambda e: deleted_canvas.configure(scrollregion=deleted_canvas.bbox("all"))
        )
        
        deleted_canvas.create_window((0, 0), window=deleted_scrollable_frame, anchor="nw")
        deleted_canvas.configure(yscrollcommand=deleted_scrollbar.set)
        
        # Configurar scroll con mouse
        def _on_mousewheel_deleted(event):
            deleted_canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        deleted_canvas.bind("<MouseWheel>", _on_mousewheel_deleted)
        
        deleted_canvas.pack(side="left", fill="both", expand=True)
        deleted_scrollbar.pack(side="right", fill="y")
        
        # Cargar tareas eliminadas
        try:
            self.cursor.execute('''
                SELECT id, titulo, descripcion, fecha_creacion, fecha_eliminacion, motivo_eliminacion
                FROM tareas_eliminadas 
                WHERE usuario_id = ?
                ORDER BY fecha_eliminacion DESC
            ''', (self.user_id,))
            deleted_tasks = self.cursor.fetchall()
            
            if deleted_tasks:
                row = 0
                col = 0
                for task in deleted_tasks:
                    self.create_deleted_task_card(task, deleted_scrollable_frame, row, col)
                    col += 1
                    if col >= 3:  # 3 columnas
                        col = 0
                        row += 1
            else:
                # Mensaje cuando no hay tareas eliminadas
                no_tasks_label = tk.Label(deleted_scrollable_frame,
                                         text="No hay tareas eliminadas para mostrar.",
                                         font=('Segoe UI', 14),
                                         bg='#e8f5f1',
                                         fg='#74b9ff',
                                         justify='center')
                no_tasks_label.pack(expand=True, fill='both', pady=50)
                
        except Exception as e:
            print(f"Error al cargar tareas eliminadas: {e}")
        
        # Botón cerrar
        close_btn = tk.Button(main_frame,
                             text="Cerrar",
                             font=('Segoe UI', 12, 'bold'),
                             bg='#6c757d',
                             fg='white',
                             relief='flat',
                             padx=30,
                             pady=10,
                             cursor='hand2',
                             command=deleted_window.destroy)
        close_btn.pack(pady=(15, 0))
    
    def create_deleted_task_card(self, task_data, parent_frame, row, col):
        """Crear tarjeta de tarea eliminada con opción de restaurar"""
        task_id, titulo, descripcion, fecha_creacion, fecha_eliminacion, motivo = task_data
        
        # Card principal con ancho fijo
        card = tk.Frame(parent_frame, bg='#f8f9fa', relief='solid', bd=1, width=350, height=220)
        card.grid(row=row, column=col, padx=10, pady=5, sticky="nw")
        card.grid_propagate(False)  # Mantener tamaño fijo
        
        # Línea superior de color rojo para eliminadas
        top_line = tk.Frame(card, bg='#ff6b6b', height=4)
        top_line.pack(fill=tk.X)
        
        # Contenido de la tarjeta
        content_frame = tk.Frame(card, bg='#f8f9fa')
        content_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=10)
        
        # Título
        title_label = tk.Label(content_frame, 
                              text=titulo,
                              font=('Segoe UI', 14, 'bold'),
                              bg='#f8f9fa',
                              fg='#636e72',
                              anchor='w',
                              wraplength=320)
        title_label.pack(fill=tk.X, pady=(0, 8))
        
        # Descripción (si existe) - limitada
        if descripcion:
            desc_text = descripcion[:80] + "..." if len(descripcion) > 80 else descripcion
            desc_label = tk.Label(content_frame,
                                 text=desc_text,
                                 font=('Segoe UI', 10),
                                 bg='#f8f9fa',
                                 fg='#636e72',
                                 anchor='w',
                                 wraplength=320,
                                 justify='left')
            desc_label.pack(fill=tk.X, pady=(0, 8))
        
        # Fecha de creación
        try:
            fecha_creacion_obj = datetime.strptime(fecha_creacion, '%Y-%m-%d %H:%M:%S')
            fecha_creacion_formatted = fecha_creacion_obj.strftime('%d/%m/%Y')
        except:
            fecha_creacion_formatted = str(fecha_creacion)
        
        fecha_creacion_label = tk.Label(content_frame,
                                       text=f"Creada: {fecha_creacion_formatted}",
                                       font=('Segoe UI', 9),
                                       bg='#f8f9fa',
                                       fg='#74b9ff',
                                       anchor='w')
        fecha_creacion_label.pack(fill=tk.X, pady=(0, 5))
        
        # Fecha de eliminación
        try:
            fecha_elim_obj = datetime.strptime(fecha_eliminacion, '%Y-%m-%d %H:%M:%S')
            fecha_elim_formatted = fecha_elim_obj.strftime('%d/%m/%Y %H:%M')
        except:
            fecha_elim_formatted = str(fecha_eliminacion)
        
        fecha_elim_label = tk.Label(content_frame,
                                   text=f"Eliminada: {fecha_elim_formatted}",
                                   font=('Segoe UI', 9),
                                   bg='#f8f9fa',
                                   fg='#ff6b6b',
                                   anchor='w')
        fecha_elim_label.pack(fill=tk.X, pady=(0, 10))
        
        # Frame para botón de restaurar
        actions_frame = tk.Frame(content_frame, bg='#f8f9fa')
        actions_frame.pack(fill=tk.X, side=tk.BOTTOM)
        
        # Botón Restaurar
        btn_restore = tk.Button(actions_frame,
                               text="↩️ Restaurar",
                               font=('Segoe UI', 10, 'bold'),
                               bg='#00b894',
                               fg='white',
                               relief='flat',
                               padx=15,
                               pady=8,
                               cursor='hand2',
                               command=lambda: self.restore_task(task_id, titulo, descripcion, fecha_creacion))
        btn_restore.pack(side=tk.RIGHT)
    
    def restore_task(self, task_id, titulo, descripcion, fecha_creacion):
        """Restaurar tarea eliminada"""
        if messagebox.askyesno("Confirmar", f"¿Restaurar la tarea '{titulo}'?"):
            try:
                # Insertar de nuevo en tareas activas
                self.cursor.execute('''
                    INSERT INTO tareas (titulo, descripcion, completada, fecha_creacion, usuario_id)
                    VALUES (?, ?, 0, ?, ?)
                ''', (titulo, descripcion, fecha_creacion, self.user_id))
                
                # Eliminar de tareas eliminadas
                self.cursor.execute('DELETE FROM tareas_eliminadas WHERE id = ?', (task_id,))
                
                self.conn.commit()
                self.refresh_tasks()
                messagebox.showinfo("Éxito", "Tarea restaurada correctamente")
                
                # Cerrar ventana de eliminadas y refrescar
                for widget in self.root.winfo_children():
                    if isinstance(widget, tk.Toplevel):
                        widget.destroy()
                        
            except Exception as e:
                messagebox.showerror("Error", f"Error al restaurar tarea: {e}")
    
    def toggle_task_complete(self, task_id):
        """Cambiar estado de completada - CORREGIDO"""
        try:
            # Obtener estado actual
            self.cursor.execute('SELECT completada FROM tareas WHERE id = ? AND usuario_id = ?', 
                              (task_id, self.user_id))
            result = self.cursor.fetchone()
            if result:
                current_status = result[0]
                new_status = 1 if not current_status else 0
                
                self.cursor.execute('UPDATE tareas SET completada = ? WHERE id = ? AND usuario_id = ?', 
                                  (new_status, task_id, self.user_id))
                self.conn.commit()
                self.refresh_tasks()
        except Exception as e:
            messagebox.showerror("Error", f"Error al cambiar estado: {e}")
    
    def delete_task_by_id(self, task_id):
        """Eliminar tarea por ID"""
        if messagebox.askyesno("Confirmar", "¿Estás seguro de que quieres eliminar esta tarea?"):
            try:
                # Obtener datos de la tarea antes de eliminar
                self.cursor.execute('''
                    SELECT titulo, descripcion, fecha_creacion, completada 
                    FROM tareas WHERE id = ? AND usuario_id = ?
                ''', (task_id, self.user_id))
                task_data = self.cursor.fetchone()
                
                if task_data:
                    titulo, descripcion, fecha_creacion, completada = task_data
                    fecha_completada = datetime.now().strftime('%Y-%m-%d %H:%M:%S') if completada else None
                    
                    # Guardar en tareas eliminadas
                    self.cursor.execute('''
                        INSERT INTO tareas_eliminadas 
                        (titulo, descripcion, fecha_creacion, fecha_completada, usuario_id, motivo_eliminacion)
                        VALUES (?, ?, ?, ?, ?, ?)
                    ''', (titulo, descripcion, fecha_creacion, fecha_completada, self.user_id, 'Manual'))
                    
                    # Eliminar de tareas activas
                    self.cursor.execute('DELETE FROM tareas WHERE id = ? AND usuario_id = ?', 
                                      (task_id, self.user_id))
                    self.conn.commit()
                    self.refresh_tasks()
                    messagebox.showinfo("Éxito", "Tarea eliminada correctamente")
            except Exception as e:
                messagebox.showerror("Error", f"Error al eliminar tarea: {e}")
    
    def logout(self):
        """Cerrar sesión"""
        self.root.destroy()
        login_window = LoginWindow()
        login_window.run()
    
    def refresh_tasks(self):
        """Actualizar lista de tareas del usuario actual con filtros"""
        try:
            # Limpiar frame de tareas
            for widget in self.scrollable_frame.winfo_children():
                widget.destroy()
            
            # Construir query según el filtro
            if self.filter_mode == "pendientes":
                query = '''
                    SELECT id, titulo, descripcion, completada, fecha_creacion 
                    FROM tareas 
                    WHERE usuario_id = ? AND completada = 0
                    ORDER BY fecha_creacion DESC
                '''
            elif self.filter_mode == "completadas":
                query = '''
                    SELECT id, titulo, descripcion, completada, fecha_creacion 
                    FROM tareas 
                    WHERE usuario_id = ? AND completada = 1
                    ORDER BY fecha_creacion DESC
                '''
            else:  # todas
                query = '''
                    SELECT id, titulo, descripcion, completada, fecha_creacion 
                    FROM tareas 
                    WHERE usuario_id = ?
                    ORDER BY completada ASC, fecha_creacion DESC
                '''
            
            # Obtener tareas del usuario actual con filtro
            self.cursor.execute(query, (self.user_id,))
            tasks = self.cursor.fetchall()
            
            if tasks:
                # Configurar grid layout - 3 columnas
                row = 0
                col = 0
                for task in tasks:
                    self.create_task_card(task, row, col)
                    col += 1
                    if col >= 3:  # 3 columnas
                        col = 0
                        row += 1
            else:
                # Mensaje cuando no hay tareas
                filter_text = {
                    "todas": "No hay tareas para mostrar.",
                    "pendientes": "No hay tareas pendientes.",
                    "completadas": "No hay tareas completadas."
                }
                no_tasks_label = tk.Label(self.scrollable_frame,
                                         text=f"{filter_text[self.filter_mode]}\n¡Crea tu primera tarea!",
                                         font=('Segoe UI', 14),
                                         bg='#e8f5f1',
                                         fg='#74b9ff',
                                         justify='center')
                no_tasks_label.pack(expand=True, fill='both', pady=50)
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al cargar tareas: {e}")
    
    def add_task(self):
        """Agregar nueva tarea"""
        dialog = TaskDialog(self.root, "Agregar Tarea")
        self.root.wait_window(dialog.dialog)
        
        if dialog.result:
            titulo, descripcion = dialog.result
            try:
                self.cursor.execute('INSERT INTO tareas (titulo, descripcion, usuario_id) VALUES (?, ?, ?)', 
                                  (titulo, descripcion, self.user_id))
                self.conn.commit()
                self.refresh_tasks()
                messagebox.showinfo("Éxito", "Tarea agregada correctamente")
            except Exception as e:
                messagebox.showerror("Error", f"Error al agregar tarea: {e}")
    
    def on_closing(self):
        """Cerrar aplicación"""
        try:
            self.conn.close()
        except:
            pass
        self.root.destroy()
    
    def run(self):
        """Ejecutar aplicación principal"""
        self.root.mainloop()

class TaskDialog:
    def __init__(self, parent, title, current_title="", current_desc=""):
        self.result = None
        
        # Crear ventana modal
        self.dialog = tk.Toplevel(parent)
        self.dialog.title(title)
        self.dialog.geometry("500x550")
        self.dialog.configure(bg='#e8f5f1')
        self.dialog.transient(parent)
        self.dialog.grab_set()
        self.dialog.resizable(False, False)
        
        # Centrar ventana
        self.center_window(parent)
        
        self.create_dialog_widgets(current_title, current_desc)
    
    def center_window(self, parent):
        """Centrar ventana en la pantalla"""
        self.dialog.update_idletasks()
        x = (self.dialog.winfo_screenwidth() // 2) - (500 // 2)
        y = (self.dialog.winfo_screenheight() // 2) - (550 // 2)
        self.dialog.geometry(f"500x550+{x}+{y}")
    
    def create_dialog_widgets(self, current_title, current_desc):
        """Crear widgets del diálogo"""
        # Frame principal
        main_frame = tk.Frame(self.dialog, bg='#e8f5f1', padx=25, pady=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Título
        title_label = tk.Label(main_frame, 
                              text="Título:", 
                              font=('Segoe UI', 14, 'bold'),
                              bg='#e8f5f1', 
                              fg='#1a7a5c')
        title_label.pack(anchor=tk.W, pady=(0, 5))
        
        self.title_entry = tk.Entry(main_frame, 
                                   font=('Segoe UI', 12), 
                                   relief='solid', 
                                   bd=1,
                                   bg='white',
                                   fg='#333')
        self.title_entry.pack(fill=tk.X, pady=(0, 15), ipady=8)
        self.title_entry.insert(0, current_title)
        
        # Descripción
        desc_label = tk.Label(main_frame, 
                             text="Descripción:", 
                             font=('Segoe UI', 14, 'bold'),
                             bg='#e8f5f1', 
                             fg='#1a7a5c')
        desc_label.pack(anchor=tk.W, pady=(0, 5))
        
        # Frame para el text widget
        text_frame = tk.Frame(main_frame, bg='white', relief='solid', bd=1)
        text_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 25))
        
        self.desc_text = tk.Text(text_frame, 
                                font=('Segoe UI', 11),
                                bg='white',
                                fg='#333',
                                relief='flat',
                                wrap=tk.WORD,
                                height=12)
        
        scrollbar_text = tk.Scrollbar(text_frame, command=self.desc_text.yview)
        self.desc_text.configure(yscrollcommand=scrollbar_text.set)
        
        self.desc_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        scrollbar_text.pack(side=tk.RIGHT, fill=tk.Y, pady=5, padx=(0, 5))
        
        self.desc_text.insert(1.0, current_desc)
        
        # Frame de botones
        button_frame = tk.Frame(main_frame, bg='#e8f5f1')
        button_frame.pack(fill=tk.X, pady=(15, 0))
        
        # Botones - Guardar primero (a la derecha)
        btn_save = tk.Button(button_frame, 
                            text="Guardar",
                            font=('Segoe UI', 12, 'bold'),
                            bg='#00b894', 
                            fg='white',
                            relief='flat',
                            padx=25, 
                            pady=10,
                            cursor='hand2',
                            command=self.save)
        btn_save.pack(side=tk.RIGHT)
        
        btn_cancel = tk.Button(button_frame, 
                              text="Cancelar",
                              font=('Segoe UI', 12, 'bold'),
                              bg='#6c757d', 
                              fg='white',
                              relief='flat',
                              padx=25, 
                              pady=10,
                              cursor='hand2',
                              command=self.cancel)
        btn_cancel.pack(side=tk.RIGHT, padx=(0, 10))
        
        # Focus en el título
        self.title_entry.focus_set()
        self.title_entry.select_range(0, tk.END)
        
        # Bind teclas
        self.dialog.bind('<Return>', lambda e: self.save())
        self.dialog.bind('<Escape>', lambda e: self.cancel())
    
    def save(self):
        """Guardar cambios"""
        titulo = self.title_entry.get().strip()
        descripcion = self.desc_text.get(1.0, tk.END).strip()
        
        if not titulo:
            messagebox.showerror("Error", "El título es obligatorio")
            return
        
        self.result = (titulo, descripcion)
        self.dialog.destroy()
    
    def cancel(self):
        """Cancelar diálogo"""
        self.dialog.destroy()

def main():
    # Iniciar con ventana de login
    login_window = LoginWindow()
    login_window.run()

if __name__ == "__main__":
    main()