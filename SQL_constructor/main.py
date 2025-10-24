from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from typing import Optional, List
from models.sql_builder import SQLBuilder
import json

app = FastAPI(title="SQL Constructor", description="Веб SQL-конструктор")

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/build-query", response_class=HTMLResponse)
async def build_query(
    request: Request,
    query_type: str = Form(...),
    table_name: str = Form(""),
    select_fields: str = Form(""),
    insert_fields: str = Form(""),
    insert_values: str = Form(""),
    update_set: str = Form(""),
    delete_conditions: str = Form(""),
    where_conditions: str = Form(""),
    join_table: str = Form(""),
    join_condition: str = Form(""),
    join_type: str = Form("INNER"),
    order_field: str = Form(""),
    order_direction: str = Form("ASC"),
    group_fields: str = Form(""),
    limit_count: str = Form("")
):
    builder = SQLBuilder()
    
    if query_type == "SELECT":
        fields = [f.strip() for f in select_fields.split(",") if f.strip()] if select_fields else ["*"]
        builder.select(fields)
        if table_name:
            builder.from_table(table_name)
    elif query_type == "INSERT":
        builder.insert_into(table_name)
        if insert_fields and insert_values:
            builder.set_insert_data(insert_fields, insert_values)
    elif query_type == "UPDATE":
        builder.update(table_name)
        if update_set:
            builder.set_update_fields(update_set)
    elif query_type == "DELETE":
        builder.delete_from(table_name)
    
    if where_conditions and query_type not in ["DELETE"]:
        conditions = [c.strip() for c in where_conditions.split("AND") if c.strip()]
        for condition in conditions:
            builder.where(condition)
    
    if join_table and join_condition:
        builder.join(join_table, join_condition, join_type)
    
    if order_field:
        builder.order(order_field, order_direction)
    
    if group_fields:
        fields = [f.strip() for f in group_fields.split(",") if f.strip()]
        builder.group(fields)
    
    if limit_count:
        builder.limit(limit_count)
    
    sql_query = builder.build()
    
    return templates.TemplateResponse("index.html", {
        "request": request,
        "sql_query": sql_query,
        "form_data": {
            "query_type": query_type,
            "table_name": table_name,
            "select_fields": select_fields,
            "insert_fields": insert_fields,
            "insert_values": insert_values,
            "update_set": update_set,
            "delete_conditions": delete_conditions,
            "where_conditions": where_conditions,
            "join_table": join_table,
            "join_condition": join_condition,
            "join_type": join_type,
            "order_field": order_field,
            "order_direction": order_direction,
            "group_fields": group_fields,
            "limit_count": limit_count
        }
    })

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)