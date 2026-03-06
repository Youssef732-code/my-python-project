import tkinter as tk
from tkinter import messagebox, ttk
import csv
import os

class MachineMaintenanceSystem:
    def __init__(self, window):
        self.window = window
        self.file_name = "machines.csv"
        self.setup_file()
        self.create_widgets()
    
    def setup_file(self):
        """إنشاء ملف CSV إذا لم يكن موجوداً"""
        if not os.path.exists(self.file_name):
            with open(self.file_name, "w", newline="", encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(["Machine ID", "Machine Name", "Last Maintenance", "Fault", "Status"])
    
    def validate_machine_id(self, machine_id):
        """التحقق من وجود معرف الآلة"""
        with open(self.file_name, "r", encoding='utf-8') as f:
            reader = csv.reader(f)
            next(reader)  # تخطي header
            return any(row[0] == machine_id for row in reader)
    
    def add_machine(self):
        machine_id = self.entry_id.get()
        machine_name = self.entry_name.get()
        maintenance = self.entry_maintenance.get()
        
        # التحقق من المدخلات
        if not all([machine_id, machine_name, maintenance]):
            messagebox.showerror("Error", "All fields are required!")
            return
        
        if self.validate_machine_id(machine_id):
            messagebox.showerror("Error", "Machine ID already exists!")
            return
        
        try:
            with open(self.file_name, "a", newline="", encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow([machine_id, machine_name, maintenance, "None", "Operational"])
            
            messagebox.showinfo("Success", "Machine Added Successfully")
            self.clear_entries()
            self.view_machines()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to add machine: {e}")
    
    def record_fault(self):
        machine_id = self.entry_id.get()
        fault = self.entry_fault.get()
        
        if not machine_id or not fault:
            messagebox.showerror("Error", "Machine ID and Fault description are required!")
            return
        
        if not self.validate_machine_id(machine_id):
            messagebox.showerror("Error", "Machine ID not found!")
            return
        
        rows = []
        updated = False
        
        try:
            with open(self.file_name, "r", encoding='utf-8') as f:
                reader = csv.reader(f)
                for row in reader:
                    if row[0] == machine_id:
                        row[3] = fault
                        row[4] = "Needs Maintenance"
                        updated = True
                    rows.append(row)
            
            with open(self.file_name, "w", newline="", encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerows(rows)
            
            if updated:
                messagebox.showinfo("Success", "Fault Recorded Successfully")
                self.clear_entries()
                self.view_machines()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to record fault: {e}")
    
    def record_maintenance(self):
        machine_id = self.entry_id.get()
        maintenance = self.entry_maintenance.get()
        
        if not machine_id or not maintenance:
            messagebox.showerror("Error", "Machine ID and Maintenance date are required!")
            return
        
        if not self.validate_machine_id(machine_id):
            messagebox.showerror("Error", "Machine ID not found!")
            return
        
        rows = []
        
        try:
            with open(self.file_name, "r", encoding='utf-8') as f:
                reader = csv.reader(f)
                for row in reader:
                    if row[0] == machine_id:
                        row[2] = maintenance
                        row[3] = "None"
                        row[4] = "Operational"
                    rows.append(row)
            
            with open(self.file_name, "w", newline="", encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerows(rows)
            
            messagebox.showinfo("Success", "Maintenance Updated Successfully")
            self.clear_entries()
            self.view_machines()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to update maintenance: {e}")
    
    def view_machines(self):
        # مسح المحتوى السابق
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        try:
            with open(self.file_name, "r", encoding='utf-8') as f:
                reader = csv.reader(f)
                header = next(reader)  # قراءة header
                for row in reader:
                    if len(row) >= 5:
                        if row[4] == "Needs Maintenance":
                            self.tree.insert("", "end", values=row, tags=('maintenance',))
                        else:
                            self.tree.insert("", "end", values=row)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to view machines: {e}")
    
    def search_machine(self):
        """البحث عن آلة محددة"""
        search_id = self.search_entry.get()
        if not search_id:
            self.view_machines()
            return
        
        # مسح العرض الحالي
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        try:
            with open(self.file_name, "r", encoding='utf-8') as f:
                reader = csv.reader(f)
                next(reader)  # تخطي header
                for row in reader:
                    if search_id.lower() in row[0].lower() or search_id.lower() in row[1].lower():
                        self.tree.insert("", "end", values=row)
        except Exception as e:
            messagebox.showerror("Error", f"Search failed: {e}")
    
    def delete_machine(self):
        """حذف آلة"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showerror("Error", "Please select a machine to delete")
            return
        
        if messagebox.askyesno("Confirm", "Are you sure you want to delete this machine?"):
            machine_id = self.tree.item(selected[0])['values'][0]
            
            rows = []
            with open(self.file_name, "r", encoding='utf-8') as f:
                reader = csv.reader(f)
                for row in reader:
                    if row[0] != machine_id:
                        rows.append(row)
            
            with open(self.file_name, "w", newline="", encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerows(rows)
            
            self.view_machines()
            messagebox.showinfo("Success", "Machine deleted successfully")
    
    def clear_entries(self):
        """مسح حقول الإدخال"""
        self.entry_id.delete(0, tk.END)
        self.entry_name.delete(0, tk.END)
        self.entry_maintenance.delete(0, tk.END)
        self.entry_fault.delete(0, tk.END)
        self.search_entry.delete(0, tk.END)
    
    def create_widgets(self):
        """إنشاء واجهة المستخدم"""
        # العنوان
        title = tk.Label(self.window, text="Machine Maintenance Tracking System", 
                        font=("Arial", 16, "bold"))
        title.pack(pady=10)
        
        # إطار الإدخال
        input_frame = ttk.LabelFrame(self.window, text="Machine Information", padding=10)
        input_frame.pack(pady=10, padx=20, fill="x")
        
        ttk.Label(input_frame, text="Machine ID:").grid(row=0, column=0, sticky="w")
        self.entry_id = ttk.Entry(input_frame, width=30)
        self.entry_id.grid(row=0, column=1, pady=5)
        
        ttk.Label(input_frame, text="Machine Name:").grid(row=1, column=0, sticky="w")
        self.entry_name = ttk.Entry(input_frame, width=30)
        self.entry_name.grid(row=1, column=1, pady=5)
        
        ttk.Label(input_frame, text="Maintenance Date (YYYY-MM-DD):").grid(row=2, column=0, sticky="w")
        self.entry_maintenance = ttk.Entry(input_frame, width=30)
        self.entry_maintenance.grid(row=2, column=1, pady=5)
        
        ttk.Label(input_frame, text="Fault Description:").grid(row=3, column=0, sticky="w")
        self.entry_fault = ttk.Entry(input_frame, width=30)
        self.entry_fault.grid(row=3, column=1, pady=5)
        
        # إطار الأزرار
        button_frame = ttk.Frame(self.window)
        button_frame.pack(pady=10)
        
        ttk.Button(button_frame, text="Add Machine", command=self.add_machine, 
                  width=15).grid(row=0, column=0, padx=5)
        ttk.Button(button_frame, text="Record Fault", command=self.record_fault, 
                  width=15).grid(row=0, column=1, padx=5)
        ttk.Button(button_frame, text="Record Maintenance", command=self.record_maintenance, 
                  width=15).grid(row=0, column=2, padx=5)
        ttk.Button(button_frame, text="Delete Machine", command=self.delete_machine, 
                  width=15).grid(row=1, column=0, padx=5, pady=5)
        ttk.Button(button_frame, text="Refresh", command=self.view_machines, 
                  width=15).grid(row=1, column=1, padx=5, pady=5)
        
        # إطار البحث
        search_frame = ttk.Frame(self.window)
        search_frame.pack(pady=5)
        
        ttk.Label(search_frame, text="Search:").pack(side="left")
        self.search_entry = ttk.Entry(search_frame, width=30)
        self.search_entry.pack(side="left", padx=5)
        ttk.Button(search_frame, text="Search", command=self.search_machine).pack(side="left")
        ttk.Button(search_frame, text="Clear", command=self.clear_entries).pack(side="left", padx=5)
        
        # جدول عرض البيانات
        columns = ("Machine ID", "Machine Name", "Last Maintenance", "Fault", "Status")
        self.tree = ttk.Treeview(self.window, columns=columns, show="headings", height=10)
        
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=100)
        
        # شريط التمرير
        scrollbar = ttk.Scrollbar(self.window, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side="left", fill="both", expand=True, padx=(20, 0))
        scrollbar.pack(side="right", fill="y")
        
        # تلوين الصفوف
        self.tree.tag_configure('maintenance', background='#ffcccc')
        
        # عرض البيانات الأولية
        self.view_machines()

# تشغيل البرنامج
if __name__ == "__main__":
    window = tk.Tk()
    window.title("Machine Maintenance System")
    window.geometry("800x600")
    app = MachineMaintenanceSystem(window)
    window.mainloop()