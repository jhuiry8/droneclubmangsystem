from django.core.management.base import BaseCommand
from core.models import Role

class Command(BaseCommand):
    help = 'Initialize default roles based on club regulations'

    def handle(self, *args, **kwargs):
        roles = [
            {'name': '社長', 'description': '本社最高負責人。綜理各項社務，對外代表本社出席校內外活動與會議，對內行使決策審核權。'},
            {'name': '副社長', 'description': '協助社長執行社務，擔任各組與社長間的溝通橋樑。代理社長職務。'},
            {'name': '活動公關組-活動', 'description': '負責各項活動流程規劃與企劃書撰寫。'},
            {'name': '活動公關組-公關', 'description': '負責對外聯繫、友社交流、校內外機關接洽及贊助洽談。'},
            {'name': '活動公關組-宣傳', 'description': '負責社群媒體經營、海報設計及影音文宣製作。'},
            {'name': '教學技術組-教學', 'description': '負責規劃社課、空拍技巧指導、安全法規宣導、航空知識與模擬器教學。'},
            {'name': '教學技術組-器材', 'description': '負責公用機具與零件採購、財產造冊管理、機體維修保養與故障排除。'},
            {'name': '行政庶務組-執秘', 'description': '負責會議紀錄、社團評鑑資料彙整建檔及一般文書處理。'},
            {'name': '行政庶務組-總務', 'description': '負責社費管理、帳冊記錄、郵局帳本保存、社團印章保存、預算與決算報告編列。'},
            {'name': '行政庶務組-場地', 'description': '負責社課教室、室內場地借用，以及室外合法飛行空域之查詢與申請。'},
        ]

        for role_data in roles:
            Role.objects.get_or_create(
                name=role_data['name'],
                defaults={'description': role_data['description']}
            )
            self.stdout.write(self.style.SUCCESS(f"Successfully ensured role: {role_data['name']}"))
