import sys, cv2, numpy as np
src, out = sys.argv[1], sys.argv[2]
im = cv2.imread(src).astype(np.float32)
B, G, R = im[..., 0], im[..., 1], im[..., 2]
# mavi-mor zemin: B baskın
mavi = (B - np.maximum(R, G))            # zemin için büyük pozitif
alfa = np.clip(1 - (mavi - 35) / 45, 0, 1)  # 35 altı kesin kişi, 80 üstü kesin zemin
m = (alfa > 0.5).astype(np.uint8)
n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)
en = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])
kisi = (lab == en).astype(np.uint8)
kisi = cv2.morphologyEx(kisi, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
# iç boşlukları doldur
ff = kisi.copy(); h, w = ff.shape; mk = np.zeros((h + 2, w + 2), np.uint8)
cv2.floodFill(ff, mk, (0, 0), 1); delik = (ff == 0)
kisi[delik] = 1
alfa = np.where(kisi > 0, alfa, 0)
alfa[delik] = 1
alfa = cv2.erode(alfa, np.ones((3, 3), np.uint8), iterations=1)
alfa = cv2.GaussianBlur(alfa, (5, 5), 0)
# mavi taşmasını temizle (despill)
kenar = (alfa < 0.98)
tavan = np.where(kenar, (R + G) / 2, np.maximum(R, G) + 6)
B2 = np.minimum(B, tavan)
temiz = np.dstack([B2, G, R])
rgba = np.dstack([temiz, alfa * 255]).clip(0, 255).astype(np.uint8)
cv2.imwrite(out, rgba)
print("ok", rgba.shape)
