# Cut images
# Cut the captcha image into 3-pieces
img3 = Image.open(captcha_image2_path) 
#  crop coordinates
l1 = 0
t1 = 0
r1 = 100
b1 = 100
captcha_p1 = img3.crop((l1, t1, r1, b1))
captcha_p1.save('C:\\Users\\nicoc\\Downloads\\captcha_p1.png') # Image with the captcha saved.

l2 = 100
t2 = 0
r2 = 170
b2 = 100
captcha_p2 = img3.crop((l2, t2, r2, b2))
captcha_p2.save('C:\\Users\\nicoc\\Downloads\\captcha_p2.png') # Image with the captcha saved.

l3 = 170
t3 = 0
r3 = 270
b3 = 100
captcha_p3 = img3.crop((l3, t3, r3, b3))
captcha_p3.save('C:\\Users\\nicoc\\Downloads\\captcha_p3.png') # Image with the captcha saved.
