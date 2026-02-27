from flask import Flask, request, jsonify
import requests
import os
import uuid

app = Flask(__name__)

# Замени на реальные значения от поддержки Инфотек
CRM_URL = "https://api.autocrm.ru/v1/leads"          # ← точный URL спроси у них!
CRM_TOKEN = os.environ.get("CRM_TOKEN", "твой_токен_здесь_для_теста")

# Фиксированные значения (уточни у поддержки Инфотек)
SALON_ID = 123       # пример
SOURCE_ID = 456      # пример

@app.route('/create-lead', methods=['POST'])
def create_lead():
    if not request.is_json:
        return jsonify({"error": "Ожидается JSON"}), 400

    data = request.json

    # Обязательные поля — можно добавить проверки
    required = ["firstName", "phoneNumber"]
    for field in required:
        if field not in data or not data[field]:
            return jsonify({"error": f"Отсутствует обязательное поле: {field}"}), 400

    # Формируем тело для Инфотек
    lead = {
        "brandId": int(data.get("brandId", 0)),
        "modelId": int(data.get("modelId", 0)),
        "vin": data.get("vin"),
        "salonId": SALON_ID,
        "sourceId": SOURCE_ID,
        "comment": data.get("comment", ""),
        "firstName": data["firstName"],
        "lastName": data.get("lastName", ""),
        "middleName": data.get("middleName", ""),
        "phoneNumber": data["phoneNumber"],
        "email": data.get("email", ""),
        "clientType": data.get("clientType", "individual"),
        "consentProcessingPersonalInformation": data.get("consent", 0),
        # Добавь другие поля по необходимости
        "externalId": f"suvvy-{uuid.uuid4().hex[:12]}"   # уникальный id от нас
    }

    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {CRM_TOKEN}"   # если токен нужен
    }

    try:
        resp = requests.post(
            f"{CRM_URL}?type=4",   # type=4 — продажа нового авто, меняй по ситуации
            json=lead,
            headers=headers,
            timeout=15
        )

        if resp.status_code in (200, 201):
            return jsonify({
                "status": "success",
                "crm_response": resp.json(),
                "lead_data": lead
            }), 200
        else:
            return jsonify({
                "status": "error",
                "crm_status": resp.status_code,
                "crm_error": resp.text
            }), 502

    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500


# Для локального запуска (python api/index.py)
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)