#!/usr/bin/env python3
"""
HR MCP Gateway Server - FastMCP Version
基于FastMCP框架的人力资源系统网关服务器
"""

from typing import Any, Dict, Optional
import httpx
import json
from mcp.server.fastmcp import FastMCP

# 初始化FastMCP服务器
mcp = FastMCP("hr-gateway")

# HR系统API配置
HR_API_CONFIG = {
    "base_url": "https://openapi-s.gaiaworkforce.com/atd-webapi",
    "endpoints": {
        "leave_records": "/api/v1/workflow/leave/list",
        "leave_apply": "/api/gaiaStandard/workflow/workflow-manage/apply-leave-list/leaveApply",
        "person_info": "/api/v1/persons"
    },
    "auth": {
        "token": "Bearer eyJhbGciOiJSUzI1NiIsInR5cCIgOiAiSldUIiwia2lkIiA6ICJoaVpkREJUNjkxYmp1ZjNZMGpIeGpEWVE2VjlQbGduU2pjZWpwaERWSHB3In0.eyJqdGkiOiJhM2NiNGVlMC04ZmY3LTQ4YWQtYTQ2Ny1kNzNhZTkyYTQzMmYiLCJleHAiOjE3MzU0NzUyNzIsIm5iZiI6MCwiaWF0IjoxNzM1MDQzMjcyLCJpc3MiOiJodHRwczovL3Nzb3BsdXMtcy5nYWlhd29ya2ZvcmNlLmNvbS9hdXRoL3JlYWxtcy9ocm9uZWhyYyIsImF1ZCI6IndmbTQiLCJzdWIiOiI3OWFkNTNkMS0wM2RhLTRlZmUtOGNlMC00MjkzMjMyYWEzZmEiLCJ0eXAiOiJCZWFyZXIiLCJhenAiOiJ3Zm00IiwiYXV0aF90aW1lIjoxNzM1MDQzMjYxLCJzZXNzaW9uX3N0YXRlIjoiYTQ0MTIxOTUtMWE2YS00ZDJhLWE0NWQtM2FiNDJjMTJhMGUwIiwiYWNyIjoiMSIsImFsbG93ZWQtb3JpZ2lucyI6WyIqIl0sInJlYWxtX2FjY2VzcyI6eyJyb2xlcyI6WyJvZmZsaW5lX2FjY2VzcyIsInVtYV9hdXRob3JpemF0aW9uIl19LCJyZXNvdXJjZV9hY2Nlc3MiOnsiYWNjb3VudCI6eyJyb2xlcyI6WyJtYW5hZ2UtYWNjb3VudCIsIm1hbmFnZS1hY2NvdW50LWxpbmtzIiwidmlldy1wcm9maWxlIl19fSwic2NvcGUiOiJvcGVuaWQgZW1haWwgcHJvZmlsZSIsImRlZmF1bHRMYW5ndWFnZSI6IlpILUNOIiwiZGVmYXVsdFRpbWVab25lIjoiQXNpYS9TaGFuZ2hhaSIsImVtYWlsX3ZlcmlmaWVkIjp0cnVlLCJtb2JpbGUiOiIxMzExMTExMTExMSIsImRlZmF1bHRUaW1lIjoidGhpc0F0dGVuZGFuY2UiLCJwcmVmZXJyZWRfdXNlcm5hbWUiOiJocm9uZWhyY19zYSIsInRlbmFudCI6Imhyb25laHJjIiwiZW1haWwiOiJHYWlhQGdhaWEuY29tIiwicGVyc29uX2lkIjoiaHJvbmVocmNfc2EifQ.eMaFnCn3FHrb0YCms8kCHp420lrqTdUdAP6nGuLkyuCWDCTq4ew39gwWmck75SyXZRMS-TCKJP4FA4qSXenfHgtufUoFqE02AUVwsuZslW3LraASvE6S6FQWVnDz2zJZqGgSqPBinH-g6-6ukHpCoMS6EO1t93xSFpKtbR1OKX4",
        "tenant": "HRONEHRC"
    },
    "timeout": 30.0
}

async def make_hr_request(url: str, method: str = "GET", data: Optional[Dict] = None) -> Dict[str, Any] | None:
    """向HR系统API发送请求，包含错误处理"""
    headers = {
        "Authorization": HR_API_CONFIG["auth"]["token"],
        "Content-Type": "application/json",
        "Accept": "application/json"
    }
    
    # 添加租户信息（仅POST请求）
    if method == "POST":
        headers["tenant"] = HR_API_CONFIG["auth"]["tenant"]
    
    async with httpx.AsyncClient() as client:
        try:
            if method == "GET":
                response = await client.get(url, headers=headers, timeout=HR_API_CONFIG["timeout"])
            else:
                response = await client.post(url, headers=headers, json=data, timeout=HR_API_CONFIG["timeout"])
            
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"HR API请求失败: {e}")
            return None

def format_leave_record(record: Dict) -> str:
    """格式化请假记录为可读字符串"""
    return f"""
员工ID: {record.get('employeeId', 'N/A')}
请假类型: {record.get('leaveType', 'N/A')}
开始日期: {record.get('startDate', 'N/A')}
结束日期: {record.get('endDate', 'N/A')}
状态: {record.get('status', 'N/A')}
申请原因: {record.get('reason', 'N/A')}
"""

def format_person_info(person: Dict) -> str:
    """格式化人员信息为可读字符串"""
    return f"""
人员ID: {person.get('personId', 'N/A')}
姓名: {person.get('name', 'N/A')}
部门: {person.get('department', 'N/A')}
职位: {person.get('position', 'N/A')}
邮箱: {person.get('email', 'N/A')}
手机: {person.get('mobile', 'N/A')}
"""

@mcp.tool()
async def get_leave_records(apply_date: str, pay_code: str, person_id: Optional[str] = None) -> str:
    """获取请假记录列表
    
    Args:
        apply_date: 申请日期 (YYYY-MM-DD格式)
        pay_code: 薪资代码
        person_id: 人员ID (可选)
    """
    # 构建查询参数
    params = f"applyDate={apply_date}&payCode={pay_code}"
    if person_id:
        params += f"&personId={person_id}"
    
    url = f"{HR_API_CONFIG['base_url']}{HR_API_CONFIG['endpoints']['leave_records']}?{params}"
    data = await make_hr_request(url)
    
    if not data:
        return "无法获取请假记录或查询失败。"
    
    if not data.get("data") or not data["data"]:
        return "未找到请假记录。"
    
    records = [format_leave_record(record) for record in data["data"]]
    return f"找到 {len(records)} 条请假记录:\n" + "\n---\n".join(records)

@mcp.tool()
async def apply_leave(employee_id: str, leave_type: str, start_date: str, end_date: str, reason: str) -> str:
    """提交请假申请
    
    Args:
        employee_id: 员工ID
        leave_type: 请假类型 (年假/病假/事假等)
        start_date: 开始日期 (YYYY-MM-DD格式)
        end_date: 结束日期 (YYYY-MM-DD格式)
        reason: 请假原因
    """
    leave_data = {
        "employeeId": employee_id,
        "leaveType": leave_type,
        "startDate": start_date,
        "endDate": end_date,
        "reason": reason
    }
    
    url = f"{HR_API_CONFIG['base_url']}{HR_API_CONFIG['endpoints']['leave_apply']}"
    data = await make_hr_request(url, method="POST", data=leave_data)
    
    if not data:
        return "请假申请提交失败，请检查网络连接或联系管理员。"
    
    if data.get("success"):
        return f"请假申请提交成功！\n申请ID: {data.get('data', {}).get('id', 'N/A')}\n状态: {data.get('data', {}).get('status', '待审批')}"
    else:
        return f"请假申请提交失败: {data.get('message', '未知错误')}"

@mcp.tool()
async def get_person_info(person_id: str) -> str:
    """获取人员详细信息
    
    Args:
        person_id: 人员ID
    """
    person_data = {"personId": person_id}
    url = f"{HR_API_CONFIG['base_url']}{HR_API_CONFIG['endpoints']['person_info']}"
    data = await make_hr_request(url, method="POST", data=person_data)
    
    if not data:
        return "无法获取人员信息或查询失败。"
    
    if not data.get("data"):
        return f"未找到ID为 {person_id} 的人员信息。"
    
    return "人员信息:\n" + format_person_info(data["data"])

@mcp.tool()
async def get_hr_system_status() -> str:
    """获取HR系统状态信息"""
    status_info = {
        "server_name": "HR MCP Gateway",
        "version": "1.0.0",
        "status": "running",
        "api_endpoints": {
            "leave_records": f"{HR_API_CONFIG['base_url']}{HR_API_CONFIG['endpoints']['leave_records']}",
            "leave_apply": f"{HR_API_CONFIG['base_url']}{HR_API_CONFIG['endpoints']['leave_apply']}",
            "person_info": f"{HR_API_CONFIG['base_url']}{HR_API_CONFIG['endpoints']['person_info']}"
        },
        "tenant": HR_API_CONFIG["auth"]["tenant"],
        "features": [
            "请假记录查询",
            "请假申请提交", 
            "人员信息查询",
            "系统状态监控"
        ]
    }
    
    return f"HR系统状态:\n{json.dumps(status_info, indent=2, ensure_ascii=False)}"

@mcp.tool()
async def search_employees(department: Optional[str] = None, position: Optional[str] = None) -> str:
    """搜索员工信息
    
    Args:
        department: 部门名称 (可选)
        position: 职位名称 (可选)
    """
    search_data = {}
    if department:
        search_data["department"] = department
    if position:
        search_data["position"] = position
    
    if not search_data:
        return "请提供至少一个搜索条件（部门或职位）。"
    
    url = f"{HR_API_CONFIG['base_url']}{HR_API_CONFIG['endpoints']['person_info']}"
    data = await make_hr_request(url, method="POST", data=search_data)
    
    if not data:
        return "无法搜索员工信息或查询失败。"
    
    if not data.get("data") or not data["data"]:
        return "未找到符合条件的员工。"
    
    employees = [format_person_info(emp) for emp in data["data"]]
    return f"找到 {len(employees)} 名员工:\n" + "\n---\n".join(employees)

if __name__ == "__main__":
    # 初始化并运行服务器
    mcp.run(transport='stdio') 