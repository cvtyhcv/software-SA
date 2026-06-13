from django.http import JsonResponse, HttpResponse
import requests
import base64


def home(request):
    """Backend API首页视图"""
    return JsonResponse({
        "message": "电影推荐系统API",
        "version": "1.0",
        "endpoints": {
            "movies": "/api/v1/movies/",
            "users": "/api/v1/users/",
            "recommendations": "/api/v1/recommendations/",
            "admin": "/admin/"
        },
        "status": "running"
    })


def proxy_image(request):
    """图片代理视图，解决CORS限制问题"""
    import logging
    import traceback
    logger = logging.getLogger(__name__)
    image_url = request.GET.get('url', '')
    print(f'[DEBUG] 代理图片请求，URL: {image_url}')
    if not image_url:
        print('[DEBUG] 图片URL为空')
        return HttpResponse(status=400)

    try:
        # 验证是否为豆瓣图片URL
        if not any(domain in image_url for domain in ['doubanio.com', 'douban.com']):
            return HttpResponse(status=403)

        # 请求图片，添加适当的请求头以避免反爬虫限制
        import requests
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Referer': 'https://movie.douban.com/',
            'Accept': 'image/webp,image/apng,image/*,*/*;q=0.8'
        }
        print(f'[DEBUG] 开始请求图片: {image_url}')
        response = requests.get(image_url, timeout=5, verify=False, headers=headers)
        print(f'[DEBUG] 图片请求完成，状态码: {response.status_code}')
        
        # 如果状态码为404，返回占位图片
        if response.status_code == 404:
            print(f'[DEBUG] 图片不存在，返回占位图片: {image_url}')
            # 请求一个占位图片
            placeholder_response = requests.get('https://via.placeholder.com/200x300?text=No+Image', timeout=5, verify=False)
            return HttpResponse(placeholder_response.content, headers={
                'Content-Type': 'image/png',
                'Access-Control-Allow-Origin': '*',
                'Cache-Control': 'public, max-age=31536000'
            })
        
        response.raise_for_status()

        # 设置响应头
        content_type = response.headers.get('Content-Type', 'image/jpeg')
        print(f'[DEBUG] 图片Content-Type: {content_type}')
        response_headers = {
            'Content-Type': content_type,
            'Access-Control-Allow-Origin': '*',
            'Cache-Control': 'public, max-age=31536000'
        }

        return HttpResponse(response.content, headers=response_headers)
    except requests.exceptions.RequestException as e:
        print(f'[DEBUG] 请求异常: {type(e).__name__}: {e}')
        print(f'[DEBUG] 异常堆栈: {traceback.format_exc()}')
        # 返回占位图片
        try:
            placeholder_response = requests.get('https://via.placeholder.com/200x300?text=No+Image', timeout=5, verify=False)
            return HttpResponse(placeholder_response.content, headers={
                'Content-Type': 'image/png',
                'Access-Control-Allow-Origin': '*',
                'Cache-Control': 'public, max-age=31536000'
            })
        except:
            # 如果占位图片也请求失败，返回404
            return HttpResponse(status=404)
    except Exception as e:
        print(f'[DEBUG] 未知异常: {type(e).__name__}: {e}')
        print(f'[DEBUG] 异常堆栈: {traceback.format_exc()}')
        # 返回占位图片
        try:
            placeholder_response = requests.get('https://via.placeholder.com/200x300?text=No+Image', timeout=5, verify=False)
            return HttpResponse(placeholder_response.content, headers={
                'Content-Type': 'image/png',
                'Access-Control-Allow-Origin': '*',
                'Cache-Control': 'public, max-age=31536000'
            })
        except:
            # 如果占位图片也请求失败，返回404
            return HttpResponse(status=404)
