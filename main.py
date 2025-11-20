import json
import xml.etree.ElementTree as ET
from xml.dom import minidom
from datetime import datetime
from enum import Enum
import re
import uuid

class BookGenre(Enum):
    "Перечисление жанров книг"
    FICTION = "Художественная литература"
    SCIENCE_FICTION = "Научная фантастика"
    FANTASY = "Фэнтези"
    DETECTIVE = "Детектив"
    ROMANCE = "Роман"
    CLASSIC = "Классика"
    SCIENCE = "Наука"
    HISTORY = "История"
    BIOGRAPHY = "Биография"
    CHILDREN = "Детская литература"
    EDUCATION = "Образование"
    BUSINESS = "Бизнес"

class PaymentMethod(Enum):
    "Способы оплаты"
    CASH = "Наличные"
    CARD = "Банковская карта"
    ONLINE = "Онлайн-оплата"

class OrderStatus(Enum):
    "Статусы заказа"
    PENDING = "В обработке"
    PAID = "Оплачен"
    SHIPPED = "Отправлен"
    DELIVERED = "Доставлен"
    CANCELLED = "Отменен"

class BookStoreError(Exception):
    "Базовое исключение для книжного магазина"

    def __init__(self, message):
        self.message = message
        super().__init__(self.message)

class BookNotFoundError(BookStoreError):
    "Книга не найдена"
    pass

class InsufficientStockError(BookStoreError):
    "Недостаточно книг в наличии"
    pass

class InvalidBookIdError(BookStoreError):
    "Неверный формат ID книги"
    pass

class CustomerNotFoundError(BookStoreError):
    "Покупатель не найден"
    pass

class InvalidEmailError(BookStoreError):
    "Неверный формат email"
    pass

class OrderNotFoundError(BookStoreError):
    "Заказ не найден"
    pass

class AuthorNotFoundError(BookStoreError):
    "Автор не найден"
    pass

class PublisherNotFoundError(BookStoreError):
    "Издательство не найдено"
    pass

class Author:
    "Класс для представления автора книг"

    def __init__(self, author_id, name, birth_date=None, country=None, biography=None):
        self.author_id = author_id
        self.name = name
        self.birth_date = birth_date
        self.country = country
        self.biography = biography
        self.books = []  # Список книг автора

    def add_book(self, book):
        "Добавление книги автору"
        if book not in self.books:
            self.books.append(book)

    def get_books_count(self):
        "Получение количества книг автора"
        return len(self.books)

    def get_info(self):
        "Получение информации об авторе"
        info = f"Автор: {self.name} (ID: {self.author_id})"
        if self.country:
            info += f", Страна: {self.country}"
        if self.birth_date:
            info += f", Дата рождения: {self.birth_date}"
        info += f", Книг: {self.get_books_count()}"
        return info

    def to_dict(self):
        "Преобразование в словарь"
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
        "Создание объекта из словаря"
        return cls(
            data['author_id'],
            data['name'],
            data.get('birth_date'),
            data.get('country'),
            data.get('biography')
        )

class Publisher:
    """Класс для представления издательства"""

    def __init__(self, publisher_id, name, address=None, phone=None, email=None):
        self.publisher_id = publisher_id
        self.name = name
        self.address = address
        self.phone = phone
        self.email = email
        self.published_books = []

    def publish_book(self, book):
        """Добавление изданной книги"""
        if book not in self.published_books:
            self.published_books.append(book)

    def get_published_books_count(self):
        """Получение количества изданных книг"""
        return len(self.published_books)

    def get_info(self):
        """Получение информации об издательстве"""
        info = f"Издательство: {self.name} (ID: {self.publisher_id})"
        if self.address:
            info += f", Адрес: {self.address}"
        info += f", Издано книг: {self.get_published_books_count()}"
        return info

    def to_dict(self):
        """Преобразование в словарь"""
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
        """Создание объекта из словаря"""
        return cls(
            data['publisher_id'],
            data['name'],
            data.get('address'),
            data.get('phone'),
            data.get('email')
        )

class Book:
    "Расширенный класс книги"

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
        """Валидация ID книги"""
        if not book_id:
            raise InvalidBookIdError("ID книги не может быть пустым")

    def _validate_price(self, price):
        """Валидация цены"""
        if price < 0:
            raise ValueError("Цена не может быть отрицательной")

    def update_quantity(self, amount):
        """Обновление количества книг"""
        new_quantity = self.quantity + amount
        if new_quantity < 0:
            raise InsufficientStockError(
                f"Недостаточно книг '{self.title}'. Требуется: {-amount}, в наличии: {self.quantity}"
            )
        self.quantity = new_quantity

    def add_review(self, customer, rating, comment):
        """Добавление отзыва о книге"""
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
        """Обновление рейтинга книги"""
        if self.reviews:
            total_rating = sum(review['rating'] for review in self.reviews)
            self.rating = total_rating / len(self.reviews)

    def apply_discount(self, percentage):
        """Применение скидки к книге"""
        if not 0 <= percentage <= 100:
            raise ValueError("Процент скидки должен быть от 0 до 100")
        self.price *= (1 - percentage / 100)
        return self.price

    def get_info(self):
        """Получение подробной информации о книге"""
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
        return {
            'book_id': self.book_id,
            'title': self.title,
            'author': self.author,
            'price': self.price,
            'quantity': self.quantity,
            'genre': self.genre.value if isinstance(self.genre, BookGenre) else self.genre,
            'condition': self.condition.value,
            'publication_year': self.publication_year,
            'publisher': self.publisher.name if self.publisher else None,
            'page_count': self.page_count,
            'language': self.language,
            'rating': self.rating,
            'reviews_count': len(self.reviews),
            'date_added': self.date_added.strftime("%Y-%m-%d %H:%M:%S")
        }

    @classmethod
    def from_dict(cls, data):
        """Создание объекта из словаря"""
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
    """Расширенный класс покупателя"""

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
        """Валидация email"""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(pattern, email):
            raise InvalidEmailError(f"Неверный формат email: {email}")

    def purchase(self, book, quantity=1, payment_method=PaymentMethod.CASH):
        """Покупка книги"""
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
        """Обновление бонусных баллов"""
        points = int(amount)  # 1 балл за каждый доллар
        self.loyalty_points += points

    def add_to_wishlist(self, book):
        """Добавление книги в список желаний"""
        if book not in self.wishlist:
            self.wishlist.append(book)

    def remove_from_wishlist(self, book):
        """Удаление книги из списка желаний"""
        if book in self.wishlist:
            self.wishlist.remove(book)

    def get_purchase_statistics(self):
        """Получение статистики покупок"""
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
        """Получение информации о клиенте"""
        stats = self.get_purchase_statistics()
        return (f"Клиент: {self.name} (ID: {self.customer_id}), "
                f"Email: {self.email}, Покупок: {stats['total_purchases']}, "
                f"Потрачено: ${stats['total_spent']:.2f}, Баллы: {self.loyalty_points}")

    def to_dict(self):
        """Преобразование в словарь"""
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
        """Расчет общей суммы заказа"""
        self.total_amount = sum(item['quantity'] * item['book'].price for item in self.items)

    def add_item(self, book, quantity=1):
        """Добавление товара в заказ"""
        item = {
            'book': book,
            'quantity': quantity,
            'price': book.price,
            'subtotal': book.price * quantity
        }
        self.items.append(item)
        self._calculate_total()

    def remove_item(self, book):
        """Удаление товара из заказа"""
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
            for book_data in data['books']:
                book = Book.from_dict(book_data)
                self.books[book.book_id] = book

            # Загрузка клиентов
            self.customers = {}
            for customer_data in data['customers']:
                customer = Customer.from_dict(customer_data)
                self.customers[customer.customer_id] = customer

            print(f"Данные загружены из {filename}")

        except Exception as e:
            print(f"Ошибка при загрузке из JSON: {e}")

def main():
    # Создание магазина
    store = BookStore("Книжный магазин")

    # Создание авторов
    author1 = Author(1, "Михаил Булгаков", "1891-05-15", "Россия")
    author2 = Author(2, "Джордж Оруэлл", "1903-06-25", "Великобритания")

    # Создание издательств
    publisher1 = Publisher(1, "Эксмо", "Москва", "+7-495-411-68-86")
    publisher2 = Publisher(2, "АСТ", "Москва", "+7-495-956-39-70")

    # Добавление книг
    try:
        book1 = Book("B001", "Мастер и Маргарита", "Михаил Булгаков", 15.99, 10,
                     BookGenre.CLASSIC, 2020, publisher1, 480)
        book2 = Book("B002", "1984", "Джордж Оруэлл", 12.50, 5,
                     BookGenre.SCIENCE_FICTION, 2019, publisher2, 328)

        store.add_book(book1)
        store.add_book(book2)
        store.add_author(author1)
        store.add_author(author2)
        store.add_publisher(publisher1)
        store.add_publisher(publisher2)

    except BookStoreError as e:
        print(f"Ошибка при создании книг: {e}")

    # Добавление клиентов
    customer1 = store.add_customer("Иван Иванов", "ivan@mail.com", "+7-999-123-45-67")
    customer2 = store.add_customer("Мария Петрова", "maria@mail.com", "+7-999-987-65-43")

    # Продажи
    store.sell_book(1, "B001", 2)
    store.sell_book(2, "B002", 1)

    # Показать инвентарь
    print("\nТекущий инвентарь:")
    for book_info in store.get_inventory():
        print(book_info)

    # Сохранение данных
    store.save_to_json("bookstore_data.json")

    print("\nДемонстрация завершена успешно!")

if __name__ == "__main__":
    main()