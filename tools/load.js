/** Loads the browser scripts into one Node context, without a DOM. */
const fs = require('fs'), path = require('path'), vm = require('vm');
module.exports = () => {
    const root = path.join(__dirname, '..', 'js');
    const code = ['utils', 'map', 'abilities', 'characters', 'ai', 'game'].map(f => fs.readFileSync(path.join(root, f + '.js'), 'utf8')).join('\n') +
        '\n;({ Game, GameMap, Utils, Random, GameSettings, HunterClasses, MonsterTypes, MonsterAbilities, HunterAbilities, WildlifeTypes });';
    return vm.runInNewContext(code, { Math, console });
};
