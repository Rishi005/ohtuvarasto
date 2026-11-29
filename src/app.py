import os

from flask import (
    Blueprint,
    Flask,
    abort,
    current_app,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)

from warehouse_store import (
    WarehouseError,
    WarehouseNotFoundError,
    WarehouseStore,
)

blueprint = Blueprint("warehouses", __name__)


def get_store():
    return current_app.config["WAREHOUSE_STORE"]


def format_amount(value):
    return f"{value:g}"


def stock_message(warehouse_id, action, item_name, changed, requested):
    warehouse = get_store().get(warehouse_id)
    verb = "Added" if action == "add" else "Took"
    if changed < requested:
        return (
            f"{verb} {format_amount(changed)} of {item_name} "
            f"(requested {format_amount(requested)})."
        )
    preposition = "to" if action == "add" else "from"
    return (
        f"{verb} {format_amount(changed)} of {item_name} "
        f"{preposition} {warehouse.name}."
    )


@blueprint.get("/")
def index():
    return render_template("index.html", warehouses=get_store().get_all())


@blueprint.post("/warehouses")
def create_warehouse():
    try:
        warehouse = get_store().create(
            request.form.get("name"),
            request.form.get("capacity"),
        )
    except WarehouseError as error:
        flash(str(error), "error")
    else:
        flash(f"Warehouse '{warehouse.name}' created.", "success")
    return redirect(url_for("warehouses.index"))


@blueprint.post("/warehouses/<int:warehouse_id>/add")
def add_items(warehouse_id):
    return change_stock(warehouse_id, "add")


@blueprint.post("/warehouses/<int:warehouse_id>/take")
def take_items(warehouse_id):
    return change_stock(warehouse_id, "take")


def apply_change(warehouse_id, action):
    item_name = request.form.get("item_name")
    amount = request.form.get("amount")
    if action == "add":
        return get_store().add(warehouse_id, item_name, amount)
    return get_store().take(warehouse_id, item_name, amount)


def change_stock(warehouse_id, action):
    try:
        changed, requested = apply_change(warehouse_id, action)
    except WarehouseNotFoundError:
        abort(404)
    except WarehouseError as error:
        flash(str(error), "error")
    else:
        flash(
            stock_message(
                warehouse_id,
                action,
                request.form.get("item_name", "").strip(),
                changed,
                requested,
            ),
            "success",
        )
    return redirect(url_for("warehouses.index"))


def create_app(store=None):
    application = Flask(__name__)
    application.config["SECRET_KEY"] = os.environ.get(
        "WAREHOUSE_SECRET_KEY", "development-secret-key"
    )
    application.config["WAREHOUSE_STORE"] = store or WarehouseStore()
    application.jinja_env.filters["amount"] = format_amount
    application.register_blueprint(blueprint)
    return application


app = create_app()


if __name__ == "__main__":
    app.run(debug=True)
