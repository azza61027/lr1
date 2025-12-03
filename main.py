import json
import xml.etree.ElementTree as ET
from xml.dom import minidom
from datetime import datetime
from enum import Enum
import re
import uuid


class BookGenre(Enum):
    # "Перечисление жанров книг"
    FICTION = "Художественная литература"
    SCIENCE_FICTION = "Научная фантастика"
    FANTASY = "Фэнтези"
    DETECTIVE = "Детектив"
    ROMANCE = "Роман"
    CLASSIC = "Классика"
    SCIENCE = "Наука"
    HISTORY = "История"
    BIOGRAPHY = "Биография"


class PaymentMethod(Enum):
    # "Способы оплаты"
    CASH = "Наличные"
    CARD = "Банковская карта"
    ONLINE = "Онлайн-оплата"


class OrderStatus(Enum):
    # "Статусы заказа"
    PENDING = "В обработке"
    PAID = "Оплачен"
    SHIPPED = "Отправлен"
    DELIVERED = "Доставлен"
    CANCELLED = "Отменен"


class BookStoreError(Exception):
    # "Базовое исключение для книжного магазина"

    def __init__(self, message):
        self.message = message
        super().__init__(self.message)


class BookNotFoundError(BookStoreError):
    # "Книга не найдена"
    pass


class InsufficientStockError(BookStoreError):
    # "Недостаточно книг в наличии"
    pass


class InvalidBookIdError(BookStoreError):
    # "Неверный формат ID книги"
    pass


class CustomerNotFoundError(BookStoreError):
    # "Покупатель не найден"
    pass


class InvalidEmailError(BookStoreError):
    # "Неверный формат email"
    pass


class OrderNotFoundError(BookStoreError):
    # "Заказ не найден"
    pass


class AuthorNotFoundError(BookStoreError):
    # "Автор не найден"
    pass


class PublisherNotFoundError(BookStoreError):
    # Издательство не найдено"
    pass

class Author:
    # "Класс для представления автора книг"

    def __init__(self, author_id, name, birth_date=None, country=None, biography=None):
        self.author_id = author_id
        self.name = name
        self.birth_date = birth_date
        self.country = country
        self.biography = biography
        self.books = []  # Список книг автора

    def add_book(self, book):
        # "Добавление книги автору"
        if book not in self.books:
            self.books.append(book)

    def get_books_count(self):
        # "Получение количества книг автора"
        return len(self.books)

    def get_info(self):
        # "Получение информации об авторе"
        info = f"Автор: {self.name} (ID: {self.author_id})"
        if self.country:
            info += f", Страна: {self.country}"
        if self.birth_date:
            info += f", Дата рождения: {self.birth_date}"
        info += f", Книг: {self.get_books_count()}"
        return info

    def to_dict(self):
        # "Преобразование в словарь"
        return {
            'author_id': self.author_id,
            'name': self.name,
            'birth_date': self.birth_date,
            'country': self.country,
            'biography': self.biography,
            'books_count': self.get_books_count()
        }

    @classmethod
    def from_dict(cls, data):
        # Создание объекта из словаря"
        return cls(
            data['author_id'],
            data['name'],
            data.get('birth_date'),
            data.get('country'),
            data.get('biography')
        )

class Publisher:
    # Класс для представления издательства"""

    def __init__(self, publisher_id, name, address=None, phone=None, email=None):
        self.publisher_id = publisher_id
        self.name = name
        self.address = address
        self.phone = phone
        self.email = email
        self.published_books = []

    def publish_book(self, book):
        # "Добавление изданной книги"
        if book not in self.published_books:
            self.published_books.append(book)

    def get_published_books_count(self):
        # "Получение количества изданных книг"
        return len(self.published_books)

    def get_info(self):
        # "Получение информации об издательстве"
        info = f"Издательство: {self.name} (ID: {self.publisher_id})"
        if self.address:
            info += f", Адрес: {self.address}"
        info += f", Издано книг: {self.get_published_books_count()}"
        return info

    def to_dict(self):
        # "Преобразование в словарь"
        return {
            'publisher_id': self.publisher_id,
            'name': self.name,
            'address': self.address,
            'phone': self.phone,
            'email': self.email,
            'published_books_count': self.get_published_books_count()
        }

    @classmethod
    def from_dict(cls, data):
        # Создание объекта из словаря"""
        return cls(
            data['publisher_id'],
            data['name'],
            data.get('address'),
            data.get('phone'),
            data.get('email')
        )

class Book:
    # Расширенный класс книги"

    def __init__(self, book_id, title, author, price, quantity=0, genre=None,
                 publication_year=None,
                 publisher=None, page_count=None, language="Русский"):
        self._validate_book_id(book_id)
        self._validate_price(price)

        self.book_id = book_id
        self.title = title
        self.author = author
        self.price = price
        self.quantity = quantity
        self.genre = genre
        self.publication_year = publication_year
        self.publisher = publisher
        self.page_count = page_count
        self.language = language
        self.rating = 0.0
        self.reviews = []
        self.date_added = datetime.now()

    def _validate_book_id(self, book_id):
        # Валидация ID книги"""
        if not book_id:
            raise InvalidBookIdError("ID книги не может быть пустым")

    def _validate_price(self, price):
        # Валидация цены"""
        if price < 0:
            raise ValueError("Цена не может быть отрицательной")

    def update_quantity(self, amount):
        # Обновление количества книг"""
        new_quantity = self.quantity + amount
        if new_quantity < 0:
            raise InsufficientStockError(
                f"Недостаточно книг '{self.title}'. Требуется: {-amount}, в наличии: {self.quantity}"
            )
        self.quantity = new_quantity

    def add_review(self, customer, rating, comment):
        # Добавление отзыва о книге"""
        if not 1 <= rating <= 5:
            raise ValueError("Рейтинг должен быть от 1 до 5")

        review = {
            'customer': customer.name,
            'rating': rating,
            'comment': comment,
            'date': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        self.reviews.append(review)
        self._update_rating()

    def _update_rating(self):
        # Обновление рейтинга книги"""
        if self.reviews:
            total_rating = sum(review['rating'] for review in self.reviews)
            self.rating = total_rating / len(self.reviews)

    def apply_discount(self, percentage):
        # Применение скидки к книге"""
        if not 0 <= percentage <= 100:
            raise ValueError("Процент скидки должен быть от 0 до 100")
        self.price *= (1 - percentage / 100)
        return self.price

    def get_info(self):
        # Получение подробной информации о книге"""
        info = (f"ID: {self.book_id}, '{self.title}' - {self.author}, "
                f"${self.price:.2f}, в наличии: {self.quantity}")
        if self.genre:
            info += f", жанр: {self.genre.value if isinstance(self.genre, BookGenre) else self.genre}"
        if self.publication_year:
            info += f", год: {self.publication_year}"
        if self.rating > 0:
            info += f", рейтинг: {self.rating:.1f}/5"
        return info

    def to_dict(self):
        """Преобразование в словарь для сериализации"""
        result = {
            'book_id': self.book_id,
            'title': self.title,
            'author': self.author,
            'price': self.price,
            'quantity': self.quantity,
            'language': self.language,
            'rating': self.rating,
            'reviews_count': len(self.reviews),
            'date_added': self.date_added.strftime("%Y-%m-%d %H:%M:%S")
        }

        # Добавляем жанр, если он есть
        if self.genre:
            result['genre'] = self.genre.value if isinstance(self.genre, BookGenre) else self.genre

        # Добавляем дополнительные поля, если они есть
        if self.publication_year:
            result['publication_year'] = self.publication_year
        if self.publisher:
            result['publisher'] = self.publisher.name if hasattr(self.publisher, 'name') else str(self.publisher)
        if self.page_count:
            result['page_count'] = self.page_count

        return result

    @classmethod
    def from_dict(cls, data):
        # Создание объекта из словаря"""
        genre = None
        if 'genre' in data and data['genre']:
            try:
                genre = BookGenre(data['genre'])
            except ValueError:
                genre = data['genre']

        book = cls(
            data['book_id'],
            data['title'],
            data['author'],
            data['price'],
            data['quantity'],
            genre,
            data.get('publication_year'),
            None,  # publisher будет установлен отдельно
            data.get('page_count'),
            data.get('language', 'Русский')
        )

        if 'rating' in data:
            book.rating = data['rating']

        return book

class Customer:
    # Расширенный класс покупателя"""

    def __init__(self, customer_id, name, email, phone=None, address=None):
        self._validate_email(email)

        self.customer_id = customer_id
        self.name = name
        self.email = email
        self.phone = phone
        self.address = address
        self.purchase_history = []
        self.total_spent = 0.0
        self.loyalty_points = 0
        self.registration_date = datetime.now()
        self.e_book_library = []
        self.wishlist = []
        self.preferences = {
            'favorite_genres': [],
            'preferred_authors': [],
            'price_range': (0, 1000)
        }

    def _validate_email(self, email):
        # Валидация email"""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(pattern, email):
            raise InvalidEmailError(f"Неверный формат email: {email}")

    def purchase(self, book, quantity=1, payment_method=PaymentMethod.CASH):
        # Покупка книги"""
        try:
            if book.quantity < quantity:
                raise InsufficientStockError(
                    f"Недостаточно книг '{book.title}'. В наличии: {book.quantity}"
                )

            book.update_quantity(-quantity)
            total_price = book.price * quantity

            purchase_info = {
                'book_id': book.book_id,
                'book_title': book.title,
                'quantity': quantity,
                'total_price': total_price,
                'payment_method': payment_method.value,
                'date': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }

            self.purchase_history.append(purchase_info)
            self.total_spent += total_price
            self._update_loyalty_points(total_price)

            return purchase_info

        except BookStoreError as e:
            print(f"Ошибка при покупке: {e}")
            return None

    def _update_loyalty_points(self, amount):
        # Обновление бонусных баллов"""
        points = int(amount)  # 1 балл за каждый доллар
        self.loyalty_points += points

    def add_to_wishlist(self, book):
        # Добавление книги в список желаний"""
        if book not in self.wishlist:
            self.wishlist.append(book)

    def remove_from_wishlist(self, book):
        # Удаление книги из списка желаний"""
        if book in self.wishlist:
            self.wishlist.remove(book)

    def get_purchase_statistics(self):
        # Получение статистики покупок"""
        total_books = sum(purchase['quantity'] for purchase in self.purchase_history)
        average_purchase = self.total_spent / len(self.purchase_history) if self.purchase_history else 0

        return {
            'total_purchases': len(self.purchase_history),
            'total_books': total_books,
            'total_spent': self.total_spent,
            'average_purchase': average_purchase,
            'loyalty_points': self.loyalty_points
        }

    def get_info(self):
        # Получение информации о клиенте"""
        stats = self.get_purchase_statistics()
        return (f"Клиент: {self.name} (ID: {self.customer_id}), "
                f"Email: {self.email}, Покупок: {stats['total_purchases']}, "
                f"Потрачено: ${stats['total_spent']:.2f}, Баллы: {self.loyalty_points}")

    def to_dict(self):
        # Преобразование в словарь"""
        return {
            'customer_id': self.customer_id,
            'name': self.name,
            'email': self.email,
            'phone': self.phone,
            'address': self.address,
            'total_spent': self.total_spent,
            'loyalty_points': self.loyalty_points,
            'registration_date': self.registration_date.strftime("%Y-%m-%d %H:%M:%S"),
            'purchase_history': self.purchase_history,
            'wishlist_count': len(self.wishlist),
            'e_book_library_count': len(self.e_book_library),
            'preferences': self.preferences
        }

    @classmethod
    def from_dict(cls, data):
        """Создание объекта из словаря"""
        customer = cls(
            data['customer_id'],
            data['name'],
            data['email'],
            data.get('phone'),
            data.get('address')
        )

        if isinstance(customer.customer_id, str):
            customer.customer_id = int(customer.customer_id)

        customer.total_spent = data.get('total_spent', 0)
        customer.loyalty_points = data.get('loyalty_points', 0)
        customer.purchase_history = data.get('purchase_history', [])
        customer.e_book_library = data.get('e_book_library', [])
        customer.preferences = data.get('preferences', {
            'favorite_genres': [],
            'preferred_authors': [],
            'price_range': (0, 1000)
        })

        return customer

class Order:
    """Класс для представления заказа"""

    def __init__(self, order_id, customer, items=None):
        self.order_id = order_id
        self.customer = customer
        self.items = items or []
        self.order_date = datetime.now()
        self.status = OrderStatus.PENDING
        self.total_amount = 0.0
        self.shipping_address = customer.address
        self.payment_method = None
        self._calculate_total()

    def _calculate_total(self):
        #Расчет общей суммы заказ
        self.total_amount = sum(item['quantity'] * item['book'].price for item in self.items)

    def add_item(self, book, quantity=1):
        # Проверяем, есть ли уже такая книга в заказе
        for item in self.items:
            if item['book'].book_id == book.book_id:
                item['quantity'] += quantity
                item['price'] = book.price  # Обновляем цену
                item['subtotal'] = item['quantity'] * item['price']
                self._calculate_total()
                return

        item = {
            'book': book,
            'quantity': quantity,
            'price': book.price,  # Сохраняем цену книги
            'subtotal': book.price * quantity
        }
        self.items.append(item)
        self._calculate_total()

    def remove_item(self, book):
        #Удаление товара из заказа
        self.items = [item for item in self.items if item['book'] != book]
        self._calculate_total()

    def apply_discount(self, discount_code):
        """Применение скидки к заказу"""
        discounts = {
            'WELCOME10': 0.1,
            'STUDENT15': 0.15,
            'LOYALTY20': 0.2
        }

        if discount_code in discounts:
            discount = discounts[discount_code]
            self.total_amount *= (1 - discount)
            return f"Скидка {discount * 100}% применена"
        else:
            return "Неверный код скидки"

    def process_payment(self, payment_method):
        """Обработка оплаты заказа"""
        self.payment_method = payment_method
        self.status = OrderStatus.PAID
        return f"Заказ {self.order_id} оплачен методом {payment_method.value}"

    def complete_order(self):
        """Завершение заказа"""
        self.status = OrderStatus.DELIVERED
        # Обновление количества книг и истории покупок
        for item in self.items:
            item['book'].update_quantity(-item['quantity'])
            self.customer.purchase(item['book'], item['quantity'], self.payment_method)

    def cancel_order(self):
        """Отмена заказа"""
        self.status = OrderStatus.CANCELLED
        # Возврат книг на склад
        for item in self.items:
            item['book'].update_quantity(item['quantity'])

    def get_order_summary(self):
        """Получение сводки по заказу"""
        summary = f"Заказ #{self.order_id}\n"
        summary += f"Клиент: {self.customer.name}\n"
        summary += f"Дата: {self.order_date.strftime('%Y-%m-%d %H:%M')}\n"
        summary += f"Статус: {self.status.value}\n"
        summary += "Товары:\n"

        for item in self.items:
            summary += f"  - {item['book'].title}: {item['quantity']} x ${item['price']:.2f} = ${item['subtotal']:.2f}\n"

        summary += f"Общая сумма: ${self.total_amount:.2f}"
        return summary

    def to_dict(self):
        """Преобразование в словарь"""
        return {
            'order_id': self.order_id,
            'customer_id': self.customer.customer_id,
            'customer_name': self.customer.name,
            'order_date': self.order_date.strftime("%Y-%m-%d %H:%M:%S"),
            'status': self.status.value,
            'total_amount': self.total_amount,
            'payment_method': self.payment_method.value if self.payment_method else None,
            'shipping_address': self.shipping_address,
            'items': [
                {
                    'book_id': item['book'].book_id,
                    'book_title': item['book'].title,
                    'quantity': item['quantity'],
                    'price': item['price'],
                    'subtotal': item['subtotal']
                } for item in self.items
            ]
        }

class Employee:
    """Класс для представления сотрудника книжного магазина"""

    def __init__(self, employee_id, name, position, salary, email, phone=None):
        self.employee_id = employee_id
        self.name = name
        self.position = position  # Менеджер, продавец, кассир и т.д.
        self.salary = salary
        self.email = email
        self.phone = phone
        self.hire_date = datetime.now()
        self.is_active = True
        self.sales_count = 0
        self.total_sales_amount = 0.0

    def process_sale(self, customer, book, quantity=1):
        """Обработка продажи сотрудником"""
        try:
            purchase_info = customer.purchase(book, quantity)
            if purchase_info:
                self.sales_count += 1
                self.total_sales_amount += purchase_info['total_price']
                return purchase_info
            return None
        except BookStoreError as e:
            print(f"Ошибка при обработке продажи: {e}")
            return None

    def get_performance(self):
        """Получение показателей эффективности"""
        average_sale = self.total_sales_amount / self.sales_count if self.sales_count > 0 else 0
        return {
            'sales_count': self.sales_count,
            'total_sales_amount': self.total_sales_amount,
            'average_sale': average_sale
        }

    def get_info(self):
        """Получение информации о сотруднике"""
        performance = self.get_performance()
        return (f"Сотрудник: {self.name} (ID: {self.employee_id}), "
                f"Должность: {self.position}, Продаж: {performance['sales_count']}, "
                f"Общая сумма: ${performance['total_sales_amount']:.2f}")

    def to_dict(self):
        """Преобразование в словарь"""
        return {
            'employee_id': self.employee_id,
            'name': self.name,
            'position': self.position,
            'salary': self.salary,
            'email': self.email,
            'phone': self.phone,
            'hire_date': self.hire_date.strftime("%Y-%m-%d"),
            'is_active': self.is_active,
            'performance': self.get_performance()
        }

    @classmethod
    def from_dict(cls, data):
        """Создание объекта из словаря"""
        employee = cls(
            data['employee_id'],
            data['name'],
            data['position'],
            data['salary'],
            data['email'],
            data.get('phone')
        )
        # Восстанавливаем дополнительные поля
        if 'hire_date' in data:
            employee.hire_date = datetime.strptime(data['hire_date'], "%Y-%m-%d")
        employee.is_active = data.get('is_active', True)
        employee.sales_count = data.get('sales_count', 0)
        employee.total_sales_amount = data.get('total_sales_amount', 0.0)

        return employee

class BookStore:
    """Основной класс для управления книжным магазином"""
    def __init__(self, name):
        self.name = name
        self.books = {}
        self.customers = {}
        self.authors = {}
        self.publishers = {}
        self.orders = {}
        self.employees = {}
        self.next_customer_id = 1
        self.next_order_id = 1
        self.next_employee_id = 1

    def add_book(self, book):
        """Добавление книги в магазин"""
        try:
            self.books[book.book_id] = book
            print(f"Книга '{book.title}' добавлена в магазин")

        except BookStoreError as e:
            print(f"Ошибка при добавлении книги: {e}")

    def remove_book(self, book_id):
        """Удаление книги из магазина"""
        try:
            if book_id not in self.books:
                raise BookNotFoundError(f"Книга с ID {book_id} не найдена")

            book = self.books.pop(book_id)
            print(f"Книга '{book.title}' удалена из магазина")
            return book

        except BookStoreError as e:
            print(f"Ошибка при удалении книги: {e}")
            return None

    def find_book(self, book_id):
        """Поиск книги по ID"""
        try:
            if book_id not in self.books:
                raise BookNotFoundError(f"Книга с ID {book_id} не найдена")
            return self.books[book_id]

        except BookStoreError as e:
            print(f"Ошибка поиска: {e}")
            return None

    def find_books_by_author(self, author):
        """Поиск книг по автору"""
        return [book for book in self.books.values() if author.lower() in book.author.lower()]

    def add_customer(self, name, email, phone=None, address=None):
        """Добавление нового клиента"""
        customer_id = self.next_customer_id
        customer = Customer(customer_id, name, email, phone, address)
        self.customers[customer_id] = customer
        self.next_customer_id += 1
        return customer

    def sell_book(self, customer_id, book_id, quantity=1):
        """Продажа книги клиенту"""
        try:
            if customer_id not in self.customers:
                raise CustomerNotFoundError(f"Клиент с ID {customer_id} не найден")

            book = self.find_book(book_id)
            if not book:
                return None

            customer = self.customers[customer_id]
            result = customer.purchase(book, quantity)

            if result:
                print(f"Продажа успешна: {customer.name} купил(а) '{book.title}'")

            return result

        except BookStoreError as e:
            print(f"Ошибка при продаже: {e}")
            return None

    def get_inventory(self):
        """Получение информации о инвентаре"""
        return [book.get_info() for book in self.books.values()]

    def add_author(self, author):
        """Добавление автора"""
        self.authors[author.author_id] = author

    def add_publisher(self, publisher):
        """Добавление издательства"""
        self.publishers[publisher.publisher_id] = publisher

    def add_employee(self, employee):
        """Добавление сотрудника"""
        self.employees[employee.employee_id] = employee

    def create_order(self, customer, items):
        """Создание заказа"""
        order_id = self.next_order_id
        order = Order(order_id, customer, items)
        self.orders[order_id] = order
        self.next_order_id += 1
        return order

    # Методы для работы с файлами
    def save_to_json(self, filename):
        """Сохранение данных в JSON"""
        try:
            data = {
                'name': self.name,
                'next_customer_id': self.next_customer_id,
                'next_order_id': self.next_order_id,
                'next_employee_id': self.next_employee_id,
                'books': [book.to_dict() for book in self.books.values()],
                'customers': [customer.to_dict() for customer in self.customers.values()],
                'authors': [author.to_dict() for author in self.authors.values()],
                'publishers': [publisher.to_dict() for publisher in self.publishers.values()],
                'employees': [employee.to_dict() for employee in self.employees.values()],
                'orders': [order.to_dict() for order in self.orders.values()]
            }

            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            print(f"Данные сохранены в {filename}")

        except Exception as e:
            print(f"Ошибка при сохранении в JSON: {e}")

    def load_from_json(self, filename):
        """Загрузка данных из JSON"""
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                data = json.load(f)

            self.name = data['name']
            self.next_customer_id = data['next_customer_id']
            self.next_order_id = data['next_order_id']
            self.next_employee_id = data['next_employee_id']

            # Загрузка книг
            self.books = {}
            if 'books' in data:
                for book_data in data['books']:
                    try:
                        book = Book.from_dict(book_data)
                        self.books[book.book_id] = book
                    except Exception as e:
                        print(f"Ошибка при загрузке книги: {e}")

            # Загрузка клиентов
            self.customers = {}
            if 'customers' in data:
                for customer_data in data['customers']:
                    try:
                        customer = Customer.from_dict(customer_data)
                        # Убедимся, что ID является int
                        if isinstance(customer.customer_id, str):
                            customer.customer_id = int(customer.customer_id)
                        self.customers[customer.customer_id] = customer
                    except Exception as e:
                        print(f"Ошибка при загрузке клиента: {e}")

            # Загрузка авторов
            self.authors = {}
            if 'authors' in data:
                for author_data in data.get('authors', []):
                    try:
                        author = Author.from_dict(author_data)
                        self.authors[author.author_id] = author
                    except Exception as e:
                        print(f"Ошибка при загрузке автора: {e}")

            # Загрузка издательств
            self.publishers = {}
            if 'publishers' in data:
                for publisher_data in data.get('publishers', []):
                    try:
                        publisher = Publisher.from_dict(publisher_data)
                        self.publishers[publisher.publisher_id] = publisher
                    except Exception as e:
                        print(f"Ошибка при загрузке издательства: {e}")

            # Загрузка сотрудников
            self.employees = {}
            if 'employees' in data:
                for employee_data in data.get('employees', []):
                    try:
                        employee = Employee.from_dict(employee_data)
                        self.employees[employee.employee_id] = employee
                    except Exception as e:
                        print(f"Ошибка при загрузке сотрудника: {e}")

            # Загрузка заказов (пропускаем, так как это сложная структура)
            self.orders = {}
            print(f"✓ Данные загружены из {filename}")
            print(f"  Загружено книг: {len(self.books)}")
            print(f"  Загружено клиентов: {len(self.customers)}")

        except FileNotFoundError:
            print(f"Файл {filename} не найден")
        except json.JSONDecodeError as e:
            print(f"Ошибка формата JSON: {e}")
        except Exception as e:
            print(f"Ошибка при загрузке из JSON: {e}")
            import traceback
            traceback.print_exc()

    def save_to_xml(self, filename):
        """Сохранение данных в XML"""
        try:
            root = ET.Element('bookstore')

            # Информация о магазине
            store_info = ET.SubElement(root, 'store_info')
            ET.SubElement(store_info, 'name').text = self.name
            ET.SubElement(store_info, 'next_customer_id').text = str(self.next_customer_id)
            ET.SubElement(store_info, 'next_order_id').text = str(self.next_order_id)
            ET.SubElement(store_info, 'next_employee_id').text = str(self.next_employee_id)

            books_elem = ET.SubElement(root, 'books')
            for book in self.books.values():
                book_elem = ET.SubElement(books_elem, 'book')
                ET.SubElement(book_elem, 'book_id').text = book.book_id
                ET.SubElement(book_elem, 'title').text = book.title
                ET.SubElement(book_elem, 'author').text = book.author
                ET.SubElement(book_elem, 'price').text = str(book.price)
                ET.SubElement(book_elem, 'quantity').text = str(book.quantity)
                if book.genre:
                    ET.SubElement(book_elem, 'genre').text = book.genre.value if isinstance(book.genre,
                                                                                            BookGenre) else str(
                        book.genre)
                if book.publication_year:
                    ET.SubElement(book_elem, 'publication_year').text = str(book.publication_year)
                if book.publisher:
                    ET.SubElement(book_elem, 'publisher').text = book.publisher.name
                if book.page_count:
                    ET.SubElement(book_elem, 'page_count').text = str(book.page_count)
                ET.SubElement(book_elem, 'language').text = book.language
                ET.SubElement(book_elem, 'rating').text = str(book.rating)
                ET.SubElement(book_elem, 'reviews_count').text = str(len(book.reviews))
                ET.SubElement(book_elem, 'date_added').text = book.date_added.strftime("%Y-%m-%d %H:%M:%S")

            # Клиенты
            customers_elem = ET.SubElement(root, 'customers')
            for customer in self.customers.values():
                customer_elem = ET.SubElement(customers_elem, 'customer')
                ET.SubElement(customer_elem, 'customer_id').text = str(customer.customer_id)
                ET.SubElement(customer_elem, 'name').text = customer.name
                ET.SubElement(customer_elem, 'email').text = customer.email
                if customer.phone:
                    ET.SubElement(customer_elem, 'phone').text = customer.phone
                if customer.address:
                    ET.SubElement(customer_elem, 'address').text = customer.address
                ET.SubElement(customer_elem, 'total_spent').text = str(customer.total_spent)
                ET.SubElement(customer_elem, 'loyalty_points').text = str(customer.loyalty_points)
                ET.SubElement(customer_elem, 'registration_date').text = customer.registration_date.strftime(
                    "%Y-%m-%d %H:%M:%S")

                history_elem = ET.SubElement(customer_elem, 'purchase_history')
                for purchase in customer.purchase_history:
                    purchase_elem = ET.SubElement(history_elem, 'purchase')
                    ET.SubElement(purchase_elem, 'book_id').text = purchase['book_id']
                    ET.SubElement(purchase_elem, 'book_title').text = purchase['book_title']
                    ET.SubElement(purchase_elem, 'quantity').text = str(purchase['quantity'])
                    ET.SubElement(purchase_elem, 'total_price').text = str(purchase['total_price'])
                    ET.SubElement(purchase_elem, 'payment_method').text = purchase['payment_method']
                    ET.SubElement(purchase_elem, 'date').text = purchase['date']

                # Форматирование и сохранение XML
            xml_str = minidom.parseString(ET.tostring(root)).toprettyxml(indent="  ")
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(xml_str)

            print(f"Данные сохранены в XML файл: {filename}")

        except Exception as e:
            print(f"Ошибка при сохранении в XML: {e}")

        def load_from_xml(self, filename):
            """Загрузка данных из XML"""
            try:
                tree = ET.parse(filename)
                root = tree.getroot()

                # Информация о магазине
                store_info = root.find('store_info')
                self.name = store_info.find('name').text
                self.next_customer_id = int(store_info.find('next_customer_id').text)
                self.next_order_id = int(store_info.find('next_order_id').text)
                self.next_employee_id = int(store_info.find('next_employee_id').text)

                # Загрузка книг
                self.books = {}
                books_elem = root.find('books')
                for book_elem in books_elem.findall('book'):
                    book_id = book_elem.find('book_id').text
                    title = book_elem.find('title').text
                    author = book_elem.find('author').text
                    price = float(book_elem.find('price').text)
                    quantity = int(book_elem.find('quantity').text)

                    genre_elem = book_elem.find('genre')
                    genre = None
                    if genre_elem is not None and genre_elem.text:
                        try:
                            genre = BookGenre(genre_elem.text)
                        except ValueError:
                            genre = genre_elem.text

                    publication_year_elem = book_elem.find('publication_year')
                    publication_year = int(publication_year_elem.text) if publication_year_elem is not None else None
                    page_count_elem = book_elem.find('page_count')
                    page_count = int(page_count_elem.text) if page_count_elem is not None else None

                book = Book(book_id, title, author, price, quantity, genre, publication_year, page_count)
                self.books[book_id] = book

            except ET.ParseError as e:
                print(f"Ошибка парсинга XML: {e}")

            except Exception as e:
                print(f"Ошибка при загрузке из XML: {e}")

def main():
    # Создание книжного магазина
    store = BookStore("Книжный магазин")
    print(f"Создан магазин: {store.name}")

    # Создание авторов
    print("\n1. ДОБАВЛЕНИЕ АВТОРОВ:")
    author1 = Author(1, "Михаил Булгаков", "1891-05-15", "Россия", "Русский писатель, драматург")
    author2 = Author(2, "Джордж Оруэлл", "1903-06-25", "Великобритания", "Английский писатель и журналист")
    author3 = Author(3, "Фёдор Достоевский", "1821-11-11", "Россия", "Русский писатель и мыслитель")

    store.add_author(author1)
    store.add_author(author2)
    store.add_author(author3)
    print(f"✓ Добавлено авторов: {len(store.authors)}")

    #  Создание издательств
    print("\n2. ДОБАВЛЕНИЕ ИЗДАТЕЛЬСТВ:")
    publisher1 = Publisher(1, "Эксмо", "Москва, ул. Зорге, 1", "+7-495-411-68-86", "info@eksmo.ru")
    publisher2 = Publisher(2, "АСТ", "Москва, ул. Правды, 24", "+7-495-956-39-70", "info@ast.ru")
    publisher3 = Publisher(3, "Просвещение", "Москва, 3-й проезд Марьиной рощи, 41", "+7-495-789-12-34",
                           "info@prosv.ru")

    store.add_publisher(publisher1)
    store.add_publisher(publisher2)
    store.add_publisher(publisher3)
    print(f"✓ Добавлено издательств: {len(store.publishers)}")

    # Добавление книг
    print("\n3. ДОБАВЛЕНИЕ КНИГ В МАГАЗИН:")
    try:
        books_data = [
            ("B001", "Мастер и Маргарита", "Михаил Булгаков", 15.99, 10,
             BookGenre.CLASSIC, 2020, publisher1, 480),
            ("B002", "1984", "Джордж Оруэлл", 12.50, 5,
             BookGenre.SCIENCE_FICTION, 2019, publisher2, 328),
            ("B003", "Преступление и наказание", "Фёдор Достоевский", 14.75, 8,
             BookGenre.CLASSIC, 2018, publisher1, 672),
            ("B004", "Скотный двор", "Джордж Оруэлл", 10.25, 3,
             BookGenre.CLASSIC, 2021, publisher2, 144),
            ("B005", "Белая гвардия", "Михаил Булгаков", 13.80, 6,
             BookGenre.FICTION, 2017, publisher1, 384)
        ]

        for book_args in books_data:
            book = Book(*book_args)
            store.add_book(book)
            # Добавляем книгу автору
            for author in store.authors.values():
                if author.name == book_args[2]:
                    author.add_book(book)

        print(f"✓ Добавлено книг: {len(store.books)}")

    except BookStoreError as e:
        print(f"✗ Ошибка при создании книг: {e}")

    # Добавление клиентов
    print("\n4. РЕГИСТРАЦИЯ КЛИЕНТОВ:")
    customers_data = [
        ("Иван Иванов", "ivan@mail.com", "+7-999-123-45-67", "Москва, ул. Ленина, 10"),
        ("Мария Петрова", "maria@mail.com", "+7-999-987-65-43", "Москва, ул. Пушкина, 25"),
        ("Алексей Сидоров", "alex@mail.com", "+7-999-555-44-33", "Москва, пр. Мира, 15"),
        ("Елена Козлова", "elena@mail.com", None, "Москва, ул. Гагарина, 8")
    ]

    for customer_args in customers_data:
        store.add_customer(*customer_args)

    print(f"✓ Зарегистрировано клиентов: {len(store.customers)}")

    # Добавление сотрудников
    print("\n5. НАЙМ СОТРУДНИКОВ:")
    employees_data = [
        (1, "Анна Смирнова", "Менеджер", 50000, "anna@bookstore.ru", "+7-495-111-22-33"),
        (2, "Дмитрий Попов", "Продавец-консультант", 35000, "dmitry@bookstore.ru", "+7-495-222-33-44"),
        (3, "Ольга Новикова", "Кассир", 30000, "olga@bookstore.ru", None)
    ]

    for employee_args in employees_data:
        employee = Employee(*employee_args)
        store.add_employee(employee)

    print(f"✓ Нанято сотрудников: {len(store.employees)}")

    # Демонстрация продаж
    print("\n6. ДЕМОНСТРАЦИЯ ПРОДАЖ:")
    sales_data = [
        (1, "B001", 2),  # Иван покупает 2 экземпляра "Мастер и Маргарита"
        (1, "B002", 1),  # Иван покупает "1984"
        (2, "B003", 1),  # Мария покупает "Преступление и наказание"
        (3, "B001", 1),  # Алексей покупает "Мастер и Маргарита"
        (4, "B004", 2),  # Елена покупает 2 экземпляра "Скотный двор"
        (2, "B005", 1),  # Мария покупает "Белая гвардия"
    ]

    for customer_id, book_id, quantity in sales_data:
        store.sell_book(customer_id, book_id, quantity)

    # Демонстрация работы сотрудников
    print("\n7. РАБОТА СОТРУДНИКОВ:")
    employee_sales = [
        (2, 1, "B003", 1),  # Дмитрий продает Ивану "Преступление и наказание"
        (2, 3, "B002", 1),  # Дмитрий продает Алексею "1984"
        (1, 4, "B005", 1),  # Анна продает Елене "Белую гвардию"
    ]

    for emp_id, cust_id, book_id, quantity in employee_sales:
        employee = store.employees.get(emp_id)
        customer = store.customers.get(cust_id)
        book = store.books.get(book_id)

        if employee and customer and book:
            result = employee.process_sale(customer, book, quantity)
            if result:
                print(f"✓ {employee.name} продал(а) {customer.name} книгу '{book.title}'")
        else:
            missing = []
            if not employee:
                missing.append(f"сотрудник {emp_id}")
            if not customer:
                missing.append(f"клиент {cust_id}")
            if not book:
                missing.append(f"книга {book_id}")
            print(f"✗ Не удалось выполнить продажу: {', '.join(missing)} не найден(ы)")

    # Демонстрация создания заказов
    print("\n8. СОЗДАНИЕ ЗАКАЗОВ:")

    # Создаем заказ для Ивана (клиент с ID 1)
    customer1 = store.customers.get(1)  # Получаем клиента по ID
    if customer1:
        # Создаем пустой заказ и добавляем товары через метод add_item
        order1 = store.create_order(customer1, [])
        order1.add_item(store.books["B001"], 1)
        order1.add_item(store.books["B004"], 1)

        print("Создан заказ:")
        print(order1.get_order_summary())

        # Применяем скидку
        discount_result = order1.apply_discount("WELCOME10")
        print(f"\n{discount_result}")

        # Обрабатываем оплату
        payment_result = order1.process_payment(PaymentMethod.CARD)
        print(payment_result)

        # Завершаем заказ
        order1.complete_order()
        print(f"Статус заказа после завершения: {order1.status.value}")
    else:
        print("Ошибка: Клиент с ID 1 не найден")

    # Поиск и фильтрация
    print("\n9. ПОИСК И ФИЛЬТРАЦИЯ:")

    # Поиск книг по автору
    print("Книги Михаила Булгакова:")
    bulgakov_books = store.find_books_by_author("Булгаков")
    for book in bulgakov_books:
        print(f"  - {book.get_info()}")

    # Поиск книг по автору Оруэлла
    print("\nКниги Джорджа Оруэлла:")
    orwell_books = store.find_books_by_author("Оруэлл")
    for book in orwell_books:
        print(f"  - {book.get_info()}")

    #  Информация о клиентах
    print("\n10. ИНФОРМАЦИЯ О КЛИЕНТАХ:")
    for customer in store.customers.values():
        print(customer.get_info())

    # Информация о сотрудниках
    print("\n11. ПРОИЗВОДИТЕЛЬНОСТЬ СОТРУДНИКОВ:")
    for employee in store.employees.values():
        print(employee.get_info())

    # Текущий инвентарь
    print("\n12. ТЕКУЩИЙ ИНВЕНТАРЬ МАГАЗИНА:")
    inventory = store.get_inventory()
    for i, book_info in enumerate(inventory, 1):
        print(f"{i}. {book_info}")

    # Сохранение данных в JSON
    print("\n13. СОХРАНЕНИЕ ДАННЫХ В JSON:")
    try:
        store.save_to_json("bookstore_data.json")
    except Exception as e:
        print(f"Ошибка при сохранении: {e}")

    # Сохранение данных в XML
    print("\n14. СОХРАНЕНИЕ ДАННЫХ В XML:")
    store.save_to_xml("bookstore_data.xml")

    # Демонстрация загрузки данных
    print("\n15. ДЕМОНСТРАЦИЯ ЗАГРУЗКИ ДАННЫХ:")
    import os

    # Проверяем существование файла
    if os.path.exists("bookstore_data.json"):
        # Создаем новый магазин для демонстрации загрузки
        new_store = BookStore("Новый книжный магазин")

        # Загружаем данные из JSON
        new_store.load_from_json("bookstore_data.json")

        print(f"✓ Загружен магазин: {new_store.name}")
        print(f"✓ Книг загружено: {len(new_store.books)}")
        print(f"✓ Клиентов загружено: {len(new_store.customers)}")
        print(f"✓ Авторов загружено: {len(new_store.authors)}")
        print(f"✓ Издательств загружено: {len(new_store.publishers)}")
        print(f"✓ Сотрудников загружено: {len(new_store.employees)}")
        print(f"✓ Заказов загружено: {len(new_store.orders)}")
    else:
        print("Файл bookstore_data.json не найден. Используем текущий магазин для демонстрации.")
        new_store = store

    # Демонстрация работы с отзывами
    print("\n16. СИСТЕМА ОТЗЫВОВ:")

    if new_store.customers:
        # Берем первых двух клиентов
        customer_ids = list(new_store.customers.keys())
        customer1 = new_store.customers[customer_ids[0]] if len(customer_ids) > 0 else None
        customer2 = new_store.customers[customer_ids[1]] if len(customer_ids) > 1 else customer1

        if new_store.books:
            book_keys = list(new_store.books.keys())
            book1 = new_store.books.get("B001") or (new_store.books[book_keys[0]] if book_keys else None)
            book2 = new_store.books.get("B002") or (new_store.books[book_keys[1]] if len(book_keys) > 1 else book1)

            if book1 and book2 and customer1:
                # Добавляем отзывы
                try:
                    book1.add_review(customer1, 5, "Потрясающая книга! Читал на одном дыхании.")
                    if customer2:
                        book1.add_review(customer2, 4, "Очень интересно, но сложный сюжет.")
                    book2.add_review(customer1, 5, "Актуально как никогда. Обязательно к прочтению!")

                    print(f"Отзывы о книге '{book1.title}':")
                    print(f"  Рейтинг: {book1.rating:.1f}/5")
                    print(f"  Количество отзывов: {len(book1.reviews)}")

                    print(f"\nОтзывы о книге '{book2.title}':")
                    print(f"  Рейтинг: {book2.rating:.1f}/5")
                    print(f"  Количество отзывов: {len(book2.reviews)}")
                except Exception as e:
                    print(f"Ошибка при добавлении отзывов: {e}")
            else:
                print("Недостаточно данных для демонстрации отзывов")
        else:
            print("Нет книг для добавления отзывов")
    else:
        print("Нет клиентов для добавления отзывов")

    # Демонстрация списка желаний
    print("\n17. СПИСКИ ЖЕЛАНИЙ КЛИЕНТОВ:")

    if new_store.customers and new_store.books:
        if customer1:
            # Добавляем книги в список желаний
            book_keys = list(new_store.books.keys())
            if book_keys:
                book1 = new_store.books[book_keys[0]]
                customer1.add_to_wishlist(book1)

                if len(book_keys) > 2:
                    book3 = new_store.books[book_keys[2]]
                    customer1.add_to_wishlist(book3)

                print(f"Клиент {customer1.name} добавил в список желаний {len(customer1.wishlist)} книг")

            if customer2 and customer2 != customer1 and len(book_keys) > 3:
                book4 = new_store.books[book_keys[3]]
                customer2.add_to_wishlist(book4)
                print(f"Клиент {customer2.name} добавил в список желаний {len(customer2.wishlist)} книг")
    else:
        print("Невозможно продемонстрировать списки желаний: недостаточно данных")

    # Статистика магазина
    print("\n18. СТАТИСТИКА МАГАЗИНА:")
    if new_store.customers:
        total_books_sold = sum(len(customer.purchase_history) for customer in new_store.customers.values())
        total_revenue = sum(customer.total_spent for customer in new_store.customers.values())

        print(f"Всего продано книг: {total_books_sold}")
        print(f"Общая выручка: ${total_revenue:.2f}")
        print(f"Всего клиентов: {len(new_store.customers)}")
        print(f"Всего книг в ассортименте: {len(new_store.books)}")
    else:
        print("Нет данных для статистики")

    # Демонстрация обработки ошибок
    print("\n19. ДЕМОНСТРАЦИЯ ОБРАБОТКИ ОШИБОК:")

    # Попытка продажи несуществующей книги
    print("Попытка продажи несуществующей книги:")
    store.sell_book(1, "NON_EXISTENT", 1)

    # Попытка продажи несуществующему клиенту
    print("\nПопытка продажи несуществующему клиенту:")
    store.sell_book(999, "B001", 1)

    # Попытка продажи при недостаточном количестве
    print("\nПопытка продажи при недостаточном количестве:")
    store.sell_book(1, "B001", 100)

    print("\n" + "=" * 60)
    print("ДЕМОНСТРАЦИЯ ЗАВЕРШЕНА УСПЕШНО!")
    print("=" * 60)
    print("\nСозданные файлы:")
    print("✓ bookstore_data.json - данные в формате JSON")
    print("✓ bookstore_data.xml - данные в формате XML")
    print("\nДля повторного запуска выполните: python main.py")

if __name__ == "__main__":
    main()
