from datetime import datetime
from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, BooleanField, SelectField, SelectMultipleField, SubmitField
from wtforms.fields import DateTimeLocalField
from wtforms.validators import DataRequired, Length
from app import db
from app.users.models import User
from app.posts.models import Tag

CATEGORIES = [
    ('news', 'News'),
    ('publication', 'Publication'),
    ('tech', 'Tech'),
    ('other', 'Other')
]


class PostForm(FlaskForm):
    title = StringField(
        'Title',
        validators=[
            DataRequired(message="Заголовок є обов'язковим"),
            Length(min=2, max=150, message="Довжина заголовка від 2 до 150 символів")
        ]
    )
    content = TextAreaField(
        'Content',
        render_kw={"rows": 5, "cols": 40},
        validators=[DataRequired(message="Текст поста не може бути порожнім")]
    )
    is_active = BooleanField('Active Post', default=True)
    publish_date = DateTimeLocalField(
        'Publish Date',
        format="%Y-%m-%dT%H:%M",
        default=datetime.now
    )
    category = SelectField(
        'Category',
        choices=CATEGORIES,
        validators=[DataRequired()]
    )
    author_id = SelectField('Author', coerce=int, validators=[DataRequired()])
    tags = SelectMultipleField('Tags', coerce=int)
    submit = SubmitField('Add Post')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        authors = db.session.scalars(db.select(User).order_by(User.id)).all()
        self.author_id.choices = [(a.id, a.username) for a in authors]

        all_tags = db.session.scalars(db.select(Tag).order_by(Tag.id)).all()
        self.tags.choices = [(t.id, t.name) for t in all_tags]