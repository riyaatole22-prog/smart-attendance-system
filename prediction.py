from analytics import calculate_attendance

def predict_risk(name):

    attendance = calculate_attendance(name)

    if attendance >= 75:
        return "Low Risk"

    elif attendance >= 50:
        return "Medium Risk"

    else:
        return "High Risk"