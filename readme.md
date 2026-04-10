
-----------------------DOCKER------------------------ 
docker build -t sys_55007 .

docker run -d --restart always -v e:/Student/ThucTap/thuctap/DOCKER_DEMO/demo/data_in:/_app_/demo/data_in --name sys_55007 -p 55007:60074 sys_55007

docker save -o sys_55007.tar sys_55007
docker load -i sys_55007.tar
docker exec -it sys_55007 bash

------------------------README----------------------------
Hệ thống đánh giá thương hiệu dựa trên dữ liệu google maps

Mô tả: Đây là một webb giúp người dùng có thể tìm kiếm và đánh giá khách quan về một địa điểm nào đó thông qua các chỉ số và biểu đồ trên giao diện đơn giản và sử dụng API nôi bộ với xác thực API-Key.

Tính năng: Đánh giá một địa điểm cụ thể hoặc so sánh giữa hai địa điểm

Hướng dẫn sử dụng:
    - Đăng nhập hoặc đăng ký bằng email
    - Trang chủ, nhập tên một địa điểm và nhấn nút gửi để xem thông tin chi tiết
    - Trang so sánh, nhập hai địa điểm để hệ thống đưa ra các chỉ số và kết luận

Cài đặt:
    git clone (Backend) https://github.com/Hoang-Tri/Selenium-googlemap-/tree/master/thuctap/api_base_public
    git clone (Frontend ) https://github.com/Hoang-Tri/Selenium-googlemap-/tree/master/thuctap/website_data/laravel_12_base

    pip install -r requirements.txt
