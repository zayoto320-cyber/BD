from flask import Flask, render_template, request, redirect, url_for
from pymongo import MongoClient
from bson.objectid import ObjectId

app = Flask(__name__)

client = MongoClient('mongodb://localhost:27017/')
db = client['recipe_organizer']
recipes_collection = db['recipes']

recipes_collection.create_index([('ingredients', 1)])
recipes_collection.create_index([('tags', 1)])

@app.route('/')
def index():
    recipes = list(recipes_collection.find())
    print(f"Found {len(recipes)} recipes")
    for recipe in recipes:
        print(recipe)
    return render_template('index.html', recipes=recipes)

@app.route('/add', methods=['GET', 'POST'])
def add_recipe():
    if request.method == 'POST':
        name = request.form['name']
        ingredients = [ing.strip() for ing in request.form['ingredients'].split(',')]
        tags = [tag.strip() for tag in request.form['tags'].split(',')]
        instructions = request.form['instructions']
        print(f"Adding recipe: {name}, ingredients: {ingredients}, tags: {tags}")
        recipe = {
            'name': name,
            'ingredients': ingredients,
            'tags': tags,
            'instructions': instructions
        }
        result = recipes_collection.insert_one(recipe)
        print(f"Inserted with id: {result.inserted_id}")
        return redirect(url_for('index'))
    return render_template('add.html')

@app.route('/edit/<recipe_id>', methods=['GET', 'POST'])
def edit_recipe(recipe_id):
    if request.method == 'POST':
        name = request.form['name']
        ingredients = [ing.strip() for ing in request.form['ingredients'].split(',')]
        tags = [tag.strip() for tag in request.form['tags'].split(',')]
        instructions = request.form['instructions']
        recipes_collection.update_one(
            {'_id': ObjectId(recipe_id)},
            {'$set': {
                'name': name,
                'ingredients': ingredients,
                'tags': tags,
                'instructions': instructions
            }}
        )
        return redirect(url_for('index'))
    recipe = recipes_collection.find_one({'_id': ObjectId(recipe_id)})
    return render_template('edit.html', recipe=recipe)

@app.route('/delete/<recipe_id>', methods=['POST'])
def delete_recipe(recipe_id):
    recipes_collection.delete_one({'_id': ObjectId(recipe_id)})
    return redirect(url_for('index'))

@app.route('/search')
def search():
    tag = request.args.get('tag')
    ingredient = request.args.get('ingredient')
    query = {}
    if tag:
        query['tags'] = {'$in': [tag]}
    if ingredient:
        query['ingredients'] = {'$in': [ingredient]}
    recipes = list(recipes_collection.find(query))
    return render_template('search.html', recipes=recipes, tag=tag, ingredient=ingredient)

if __name__ == '__main__':
    app.run(debug=True)