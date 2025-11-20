class Book:
    def __init__(self, isbn, title, author, price, quantity=0, genre=None):
        self._validate_isbn(isbn)
        self.isbn = isbn
        self.title = title
        self.author = author
        self.price = price
        self.quantity = quantity
        self.genre = genre

    def _validate_isbn(self, isbn):
        if not isbn or len(isbn) < 10:
            raise InvalidISBNError(f"Неверный формат ISBN: {isbn}")

    def update_quantity(self, amount):
        new_quantity = self.quantity + amount
        if new_quantity < 0:
            raise InsufficientStockError(
                f"Недостаточно книг '{self.title}'. Требуется: {-amount}, в наличии: {self.quantity}"
            )
        self.quantity = new_quantity

    def get_info(self):
        """Получение информации о книге"""
        return (f"ISBN: {self.isbn}, '{self.title}' - {self.author}, "
                f"${self.price:.2f}, в наличии: {self.quantity}, жанр: {self.genre}")

    def to_dict(self):
        """Преобразование в словарь для сериализации"""
        return {
            'isbn': self.isbn,
            'title': self.title,
            'author': self.author,
            'price': self.price,
            'quantity': self.quantity,
            'genre': self.genre
        }

    @classmethod
    def from_dict(cls, data):
        """Создание объекта из словаря"""
        return cls(
            data['isbn'],
            data['title'],
            data['author'],
            data['price'],
            data.get('quantity', 0),
            data.get('genre')
        )class Book:
    def __init__(self, isbn, title, author, price, quantity=0, genre=None):
        self._validate_isbn(isbn)
        self.isbn = isbn
        self.title = title
        self.author = author
        self.price = price
        self.quantity = quantity
        self.genre = genre

    def _validate_isbn(self, isbn):
        """Валидация ISBN"""
        if not isbn or len(isbn) < 10:
            raise InvalidISBNError(f"Неверный формат ISBN: {isbn}")

    def update_quantity(self, amount):
        """Обновление количества книг"""
        new_quantity = self.quantity + amount
        if new_quantity < 0:
            raise InsufficientStockError(
                f"Недостаточно книг '{self.title}'. Требуется: {-amount}, в наличии: {self.quantity}"
            )
        self.quantity = new_quantity

    def get_info(self):
        """Получение информации о книге"""
        return (f"ISBN: {self.isbn}, '{self.title}' - {self.author}, "
                f"${self.price:.2f}, в наличии: {self.quantity}, жанр: {self.genre}")

    def to_dict(self):
        """Преобразование в словарь для сериализации"""
        return {
            'isbn': self.isbn,
            'title': self.title,
            'author': self.author,
            'price': self.price,
            'quantity': self.quantity,
            'genre': self.genre
        }

    @classmethod
    def from_dict(cls, data):
        """Создание объекта из словаря"""
        return cls(
            data['isbn'],
            data['title'],
            data['author'],
            data['price'],
            data.get('quantity', 0),
            data.get('genre')
        )