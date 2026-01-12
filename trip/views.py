from django.shortcuts import get_object_or_404
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from datetime import datetime
import uuid
import logging
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from django.http import HttpResponse
from .models import (
    Trip, TripSummary, TripWeather, TripTransport,
    TripHotel, TripFood, TripItinerary, TripBudget
)
from tasks.tasks import TravelTasks
from main import TripCrew  # 导入行程生成核心逻辑

logger = logging.getLogger(__name__)

class GenerateTripView(APIView):
    """生成旅行计划"""
    def post(self, request):
        data = request.data
        
        # 验证必填参数
        required_fields = ['origin', 'destination', 'startDate', 'endDate', 'numPeople']
        if not all(field in data for field in required_fields):
            return Response(
                {"success": False, "error": {"message": "缺少必要参数"}},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # 解析日期格式
        try:
            start_date = datetime.strptime(data['startDate'], '%Y-%m-%d').date()
            end_date = datetime.strptime(data['endDate'], '%Y-%m-%d').date()
        except ValueError:
            return Response(
                {"success": False, "error": {"message": "日期格式错误，应为YYYY-MM-DD"}},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # 生成行程ID
        trip_id = f"t{uuid.uuid4().hex[:8]}"
        
        # 创建行程记录
        trip = Trip.objects.create(
            trip_id=trip_id,
            origin=data['origin'],
            destination=data['destination'],
            start_date=start_date,
            end_date=end_date,
            interests=data.get('interests', ''),
            num_people=data['numPeople'],
            # 关联用户（如果提供userId）
            user_id=data.get('userId') if 'userId' in data else None
        )
        
        # 调用TripCrew生成详细内容（实际项目中可改为异步任务）
        try:
            crew = TripCrew(
                origin=data['origin'],
                destination=data['destination'],
                date_range=f"{start_date}至{end_date}",
                interests=data.get('interests', ''),
                person=data['numPeople']
            )
            crew.run()  # 生成并保存行程内容
            trip.status = 'completed'
            trip.save()
        except Exception as e:
            trip.status = 'failed'
            trip.save()
            return Response(
                {"success": False, "error": {"message": f"生成失败：{str(e)}"}},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
        
        return Response({
            "success": True,
            "tripId": trip_id,
            "message": "旅行计划已生成，请稍后查询"
        }, status=status.HTTP_201_CREATED)
class DownloadTripView(APIView):
    def get(self, request, trip_id):
        trip_summary = get_object_or_404(TripSummary, trip__trip_id=trip_id)
        content = trip_summary.markdown_content
        format_type = request.query_params.get('format', 'md')

        if format_type == 'md':
            response = HttpResponse(content, content_type='text/markdown')
            response['Content-Disposition'] = f'attachment; filename="{trip_id}.md"'
        elif format_type == 'txt':
            response = HttpResponse(content, content_type='text/plain')
            response['Content-Disposition'] = f'attachment; filename="{trip_id}.txt"'
        elif format_type == 'pdf':
            response = HttpResponse(content_type='application/pdf')
            response['Content-Disposition'] = f'attachment; filename="{trip_id}.pdf"'

            p = canvas.Canvas(response, pagesize=letter)
            p.drawString(100, 750, content)
            p.showPage()
            p.save()
        else:
            return Response({"success": False, "error": {"message": "不支持的文件格式"}}, status=status.HTTP_400_BAD_REQUEST)

        return response






class TripSummaryView(APIView):
    """获取行程总结"""
    def get(self, request, trip_id):
        trip = get_object_or_404(Trip, trip_id=trip_id)
        try:
            summary = TripSummary.objects.get(trip=trip)
            return Response({"success": True, "markdown": summary.markdown_content})
        except TripSummary.DoesNotExist:
            return Response(
                {"success": False, "error": {"message": "行程总结不存在"}},
                status=status.HTTP_404_NOT_FOUND
            )

# class TripWeatherView(APIView):
#     """获取天气信息"""
#     def get(self, request, trip_id):
#         trip = get_object_or_404(Trip, trip_id=trip_id)
#         try:
#             weather = TripWeather.objects.get(trip=trip)
#             return Response({"success": True, "markdown": weather.markdown_content})
#         except TripWeather.DoesNotExist:
#             return Response(
#                 {"success": False, "error": {"message": "天气信息不存在"}},
#                 status=status.HTTP_404_NOT_FOUND
#             )
class TripWeatherView(APIView):
    """获取天气信息"""
    def get(self, request, trip_id):
        try:
            trip = Trip.objects.get(trip_id=trip_id)
            logger.info(f"Found trip with ID: {trip_id}")
        except Trip.DoesNotExist:
            logger.error(f"Trip with ID {trip_id} not found")
            return Response(
                {"success": False, "error": {"message": "行程记录不存在"}},
                status=status.HTTP_404_NOT_FOUND
            )
        try:
            weather = TripWeather.objects.get(trip=trip)
            return Response({"success": True, "markdown": weather.markdown_content})
        except TripWeather.DoesNotExist:
            logger.error(f"Weather information for trip ID {trip_id} not found")
            return Response(
                {"success": False, "error": {"message": "天气信息不存在"}},
                status=status.HTTP_404_NOT_FOUND
            )
class TripTransportView(APIView):
    """获取交通安排"""
    def get(self, request, trip_id):
        trip = get_object_or_404(Trip, trip_id=trip_id)
        try:
            transport = TripTransport.objects.get(trip=trip)
            return Response({"success": True, "markdown": transport.markdown_content})
        except TripTransport.DoesNotExist:
            return Response(
                {"success": False, "error": {"message": "交通信息不存在"}},
                status=status.HTTP_404_NOT_FOUND
            )

class TripHotelView(APIView):
    """获取住宿信息"""
    def get(self, request, trip_id):
        trip = get_object_or_404(Trip, trip_id=trip_id)
        try:
            hotel = TripHotel.objects.get(trip=trip)
            return Response({"success": True, "markdown": hotel.markdown_content})
        except TripHotel.DoesNotExist:
            return Response(
                {"success": False, "error": {"message": "住宿信息不存在"}},
                status=status.HTTP_404_NOT_FOUND
            )

class TripFoodView(APIView):
    """获取美食推荐"""
    def get(self, request, trip_id):
        trip = get_object_or_404(Trip, trip_id=trip_id)
        try:
            food = TripFood.objects.get(trip=trip)
            return Response({"success": True, "markdown": food.markdown_content})
        except TripFood.DoesNotExist:
            return Response(
                {"success": False, "error": {"message": "美食信息不存在"}},
                status=status.HTTP_404_NOT_FOUND
            )

class TripItineraryView(APIView):
    """获取每日行程"""
    def get(self, request, trip_id):
        trip = get_object_or_404(Trip, trip_id=trip_id)
        try:
            itinerary = TripItinerary.objects.get(trip=trip)
            return Response({"success": True, "markdown": itinerary.markdown_content})
        except TripItinerary.DoesNotExist:
            return Response(
                {"success": False, "error": {"message": "行程安排不存在"}},
                status=status.HTTP_404_NOT_FOUND
            )

class TripBudgetView(APIView):
    """获取预算明细"""
    def get(self, request, trip_id):
        trip = get_object_or_404(Trip, trip_id=trip_id)
        try:
            budget = TripBudget.objects.get(trip=trip)
            return Response({"success": True, "markdown": budget.markdown_content})
        except TripBudget.DoesNotExist:
            return Response(
                {"success": False, "error": {"message": "预算信息不存在"}},
                status=status.HTTP_404_NOT_FOUND
            )

class TripStatusView(APIView):
    """获取行程状态"""
    def get(self, request, trip_id):
        trip = get_object_or_404(Trip, trip_id=trip_id)
        return Response({
            "success": True,
            "status": trip.status,
            "updatedAt": trip.updated_at.isoformat()
        })

class RegenerateTripView(APIView):
    """重新生成行程（保留原行程ID，覆盖原有内容）"""
    def post(self, request, trip_id):
        trip = get_object_or_404(Trip, trip_id=trip_id)
        
        # 验证行程状态
        if trip.status == 'generating':
            return Response(
                {"success": False, "error": {"message": "行程正在生成中，请稍后再试"}},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # 更新行程状态
        trip.status = 'generating'
        trip.save()
        
        try:
            # 重新调用TripCrew生成内容
            crew = TripCrew(
                origin=trip.origin,
                destination=trip.destination,
                date_range=f"{trip.start_date}至{trip.end_date}",
                interests=trip.interests,
                person=trip.num_people
            )
            crew.run()  # 生成并保存行程内容
            trip.status = 'completed'
            trip.save()
            
            return Response({
                "success": True,
                "message": "行程已重新生成"
            })
        except Exception as e:
            trip.status = 'failed'
            trip.save()
            return Response(
                {"success": False, "error": {"message": f"重新生成失败：{str(e)}"}},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

class DeleteTripView(APIView):
    """删除行程（级联删除所有关联数据）"""
    permission_classes = [IsAuthenticated]  # 确保只有认证用户才能删除
    
    def delete(self, request, trip_id):
        trip = get_object_or_404(Trip, trip_id=trip_id)
        
        # 验证用户权限
        if request.user.is_authenticated and trip.user_id != request.user.id:
            return Response(
                {"success": False, "error": {"message": "无权删除此行程"}},
                status=status.HTTP_403_FORBIDDEN
            )
        
        try:
            trip.delete()  # 级联删除所有关联数据
            return Response({"success": True, "message": "行程已删除"})
        except Exception as e:
            return Response(
                {"success": False, "error": {"message": f"删除失败：{str(e)}"}},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

class ReviseTripPlanView(APIView):
    """根据用户反馈修订旅行计划"""
    def post(self, request, trip_id):
        # 获取请求体中的用户反馈
        user_feedback = request.data.get('user_feedback')
        
        # 验证必要参数
        if not user_feedback:
            return Response({
                "success": False,
                "error": {"message": "缺少必要参数: user_feedback"}
            }, status=status.HTTP_400_BAD_REQUEST)
            
        # 获取对应的行程
        try:
            trip = get_object_or_404(Trip, trip_id=trip_id)
        except Trip.DoesNotExist:
            return Response({
                "success": False,
                "error": {"message": f"行程 ID {trip_id} 不存在"}
            }, status=status.HTTP_404_NOT_FOUND)
            
        # 验证行程状态
        if trip.status not in ['completed', 'revising']:
            return Response({
                "success": False,
                "error": {"message": f"当前行程状态为 '{trip.get_status_display()}'，无法进行修订"}
            }, status=status.HTTP_400_BAD_REQUEST)
            
        # 获取原计划内容
        try:
            summary = TripSummary.objects.get(trip=trip)
            previous_plan = summary.markdown_content
        except TripSummary.DoesNotExist:
            return Response({
                "success": False,
                "error": {"message": "未找到原始行程内容，无法修订"}
            }, status=status.HTTP_400_BAD_REQUEST)
            
        # 更新行程状态为"修订中"
        trip.status = "revising"
        trip.save()
        
        logger.info(f"开始修订行程: trip_id={trip_id}, 用户反馈: {user_feedback[:50]}...")
        
        try:
            # 创建 TravelTasks 实例
            travel_tasks = TravelTasks()
            
            # 定义回调函数
            def update_trip_status(result):
                try:
                    trip.status = "completed"
                    trip.save()
                    
                    # 更新行程内容
                    summary.markdown_content = result
                    summary.save()
                    
                    logger.info(f"行程修订成功: trip_id={trip_id}")
                    return {"status": "success", "message": "行程修订成功"}
                except Exception as e:
                    trip.status = "failed"
                    trip.save()
                    logger.error(f"行程修订保存失败: trip_id={trip_id}, 错误: {str(e)}")
                    return {"status": "error", "message": str(e)}
            
            # 创建修订任务
            revise_task = travel_tasks.Revise_Plan(
                agent="ReviseAgent",
                previous_plan=previous_plan,
                user_feedback=user_feedback
            )
            
            # 执行任务（实际项目中建议使用异步队列）
            result = revise_task.execute(callback=update_trip_status)
            
            return Response({
                "success": True,
                "message": "行程修订已开始，请稍后查询结果",
                "trip_id": trip.trip_id,
                "status": trip.status
            }, status=status.HTTP_200_OK)
            
        except Exception as e:
            # 记录错误日志
            logger.error(f"行程修订失败: trip_id={trip_id}, 错误: {str(e)}", exc_info=True)
            
            # 恢复行程状态
            trip.status = "completed"
            trip.save()
            
            return Response({
                "success": False,
                "error": {"message": "行程修订失败，请稍后重试"}
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)