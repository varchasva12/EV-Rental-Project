import qrcode
base_url = "http://192.168.1.100:8000/start-scooter/"

for i in range(1,11):
    url = base_url + str(i)

    img = qrcode.make(url)

    img.save(f"scooter_{i}.png")

print("QR codes generated")