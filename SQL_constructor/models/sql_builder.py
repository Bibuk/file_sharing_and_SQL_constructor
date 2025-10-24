class SQLBuilder:
    def __init__(self):
        self.query_type = None
        self.table_name = None
        self.fields = []
        self.conditions = []
        self.joins = []
        self.order_by = []
        self.group_by = []
        self.having = []
        self.limit_count = None
        self.insert_fields = []
        self.insert_values = []
        self.update_fields = []
        
    def select(self, fields=None):
        self.query_type = "SELECT"
        if fields:
            self.fields = fields if isinstance(fields, list) else [fields]
        else:
            self.fields = ["*"]
        return self
    
    def insert_into(self, table):
        self.query_type = "INSERT INTO"
        self.table_name = table
        return self
    
    def update(self, table):
        self.query_type = "UPDATE"
        self.table_name = table
        return self
    
    def delete_from(self, table):
        self.query_type = "DELETE FROM"
        self.table_name = table
        return self
    
    def from_table(self, table):
        self.table_name = table
        return self
    
    def set_insert_data(self, fields, values):
        if fields and values:
            self.insert_fields = [f.strip() for f in fields.split(",") if f.strip()]
            self.insert_values = [v.strip() for v in values.split(",") if v.strip()]
        return self
    
    def set_update_fields(self, set_clause):
        if set_clause:
            self.update_fields = [f.strip() for f in set_clause.split(",") if f.strip()]
        return self
    
    def where(self, condition):
        if condition:
            self.conditions.append(condition)
        return self
    
    def join(self, table, on_condition, join_type="INNER"):
        if table and on_condition:
            self.joins.append(f"{join_type} JOIN {table} ON {on_condition}")
        return self
    
    def order(self, field, direction="ASC"):
        if field:
            self.order_by.append(f"{field} {direction}")
        return self
    
    def group(self, fields):
        if fields:
            if isinstance(fields, str):
                self.group_by.append(fields)
            else:
                self.group_by.extend(fields)
        return self
    
    def limit(self, count):
        if count and count.isdigit():
            self.limit_count = int(count)
        return self
    
    def build(self):
        if not self.query_type:
            return ""
        
        query_parts = []
        
        if self.query_type == "SELECT":
            query_parts.append(f"SELECT {', '.join(self.fields)}")
            if self.table_name:
                query_parts.append(f"FROM {self.table_name}")
        
        elif self.query_type == "INSERT INTO":
            query_parts.append(f"INSERT INTO {self.table_name}")
            if self.insert_fields and self.insert_values:
                fields_str = ", ".join(self.insert_fields)
                values_str = ", ".join(self.insert_values)
                query_parts.append(f"({fields_str}) VALUES ({values_str})")
            else:
                query_parts.append("(column1, column2) VALUES (value1, value2)")
        
        elif self.query_type == "UPDATE":
            query_parts.append(f"UPDATE {self.table_name}")
            if self.update_fields:
                query_parts.append(f"SET {', '.join(self.update_fields)}")
            else:
                query_parts.append("SET column1 = value1")
        
        elif self.query_type == "DELETE FROM":
            query_parts.append(f"DELETE FROM {self.table_name}")
        
        for join in self.joins:
            query_parts.append(join)
        
        if self.conditions:
            query_parts.append(f"WHERE {' AND '.join(self.conditions)}")
        
        if self.group_by:
            query_parts.append(f"GROUP BY {', '.join(self.group_by)}")
        
        if self.order_by:
            query_parts.append(f"ORDER BY {', '.join(self.order_by)}")
        
        if self.limit_count:
            query_parts.append(f"LIMIT {self.limit_count}")
        
        return "\n".join(query_parts)