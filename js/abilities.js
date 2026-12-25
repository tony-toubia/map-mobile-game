/**
 * Every ability in the game. Damage, cooldown and duration follow the balance
 * overhaul; ranges are tuned for the third-person camera (20 units = 1 m).
 *
 * target:  'aim'    fires where the crosshair points
 *          'ground' picks a spot on the ground within range (hold to preview)
 *          'ally'   auto-picks the best friendly target
 *          'self'   needs no target
 */
class Ability {
    constructor(def) {
        Object.assign(this, def);
        this.level = 1;
        this.maxLevel = 3;
        this.current = 0;
    }
    get power() { return this.damage * (1 + (this.level - 1) * 0.25); }
    get reach() { return (this.range || 0) * (1 + (this.level - 1) * 0.12); }
    get time() { return (this.duration || 0) * (1 + (this.level - 1) * 0.18); }
    get fullCooldown() { return this.cooldown * Math.pow(0.88, this.level - 1); }
    get ready() { return this.current <= 0; }
    upgrade() {
        if (this.level >= this.maxLevel) return false;
        this.level++;
        return true;
    }
}

const gun = (over) => (game, user, aim, a) => game.shoot(user, aim, { damage: a.power, kind: 'bullet', speed: 2600, range: a.reach, ...over });

const HunterAbilities = {
    assault: {
        primary: { id: 'assault_rifle', name: 'Assault Rifle', short: 'Rifle', description: 'Steady automatic fire.', target: 'aim', cooldown: 0.25, damage: 5, range: 1500, cast: gun({ color: 0xffc46b, spread: 0.012 }) },
        secondary: { id: 'grenade', name: 'Frag Grenade', short: 'Grenade', description: 'Lobbed explosive with a wide blast.', target: 'ground', cooldown: 10, damage: 25, range: 620, radius: 130,
            cast: (g, u, t, a) => g.lob(u, t, { kind: 'grenade', damage: a.power, blast: a.radius, color: 0xffa040 }) },
        ability1: { id: 'damage_boost', name: 'Adrenaline Rush', short: 'Rush', description: '+30% damage and +15% speed for 5 seconds.', target: 'self', cooldown: 25, duration: 5,
            cast: (g, u, t, a) => { u.addBuff({ id: 'damage_boost', name: 'Adrenaline', duration: a.time, damage: 1.3, speed: 1.15, color: 0xff5533 }); g.fx('buff', { ent: u, color: 0xff5533 }); } },
        ability2: { id: 'rocket', name: 'Rocket Launcher', short: 'Rocket', description: 'Heavy rocket with splash damage.', target: 'aim', cooldown: 18, damage: 45, range: 2000,
            cast: (g, u, t, a) => g.shoot(u, t, { kind: 'rocket', damage: a.power, blast: 120, speed: 1000, range: a.reach, r: 8, color: 0xff7a30 }) }
    },
    trapper: {
        primary: { id: 'smg', name: 'SMG', short: 'SMG', description: 'Very fast fire, best up close.', target: 'aim', cooldown: 0.18, damage: 3, range: 1100, cast: gun({ color: 0x9dff70, spread: 0.022 }) },
        secondary: { id: 'harpoon', name: 'Harpoon', short: 'Harpoon', description: 'Slows the monster by 40%.', target: 'aim', cooldown: 14, damage: 8, duration: 2.5, range: 1100,
            cast: (g, u, t, a) => g.shoot(u, t, { kind: 'harpoon', damage: a.power, speed: 1700, range: a.reach, r: 10, color: 0x59f2ff, onHit: e => e.addBuff({ id: 'slowed', name: 'Harpooned', duration: a.time, speed: 0.6, bad: true, color: 0x59f2ff }) }) },
        ability1: { id: 'trap', name: 'Bear Trap', short: 'Trap', description: 'Holds the monster in place for a moment.', target: 'ground', cooldown: 20, damage: 12, duration: 1.5, range: 420, radius: 50,
            cast: (g, u, t, a) => g.placeTrap(u, t, a) },
        ability2: { id: 'lockdown', name: 'Lockdown Dome', short: 'Dome', description: 'Energy dome that locks everyone inside together.', target: 'self', cooldown: 75, duration: 12, radius: 430,
            cast: (g, u, t, a) => g.deployDome(u, a) }
    },
    medic: {
        primary: { id: 'pistol', name: 'Marksman Pistol', short: 'Pistol', description: 'Accurate at any distance.', target: 'aim', cooldown: 0.45, damage: 6, range: 1900, cast: gun({ color: 0xbfe6ff, spread: 0.002 }) },
        secondary: { id: 'field_mend', name: 'Field Mend', short: 'Mend', description: 'Heals you and everyone nearby.', target: 'self', cooldown: 18, damage: 30, range: 340,
            cast: (g, u, t, a) => g.healBurst(u, a) },
        ability1: { id: 'heal_beam', name: 'Healing Beam', short: 'Heal', description: 'Mends the most wounded ally in reach.', target: 'ally', cooldown: 0.6, damage: 4, range: 620,
            cast: (g, u, t, a) => { g.heal(t.ent, a.power * 1.5, u); g.fx('beam', { from: u, to: t.ent, color: 0x55ff9a }); } },
        ability2: { id: 'revive', name: 'Rapid Revive', short: 'Revive', description: 'Instantly brings back a downed ally in reach.', target: 'self', cooldown: 40, range: 420,
            cast: (g, u, t, a) => g.rapidRevive(u, a) }
    },
    support: {
        primary: { id: 'shotgun', name: 'Shotgun', short: 'Shotgun', description: 'Devastating at close range.', target: 'aim', cooldown: 0.9, damage: 20, range: 620,
            cast: (g, u, t, a) => { for (let i = 0; i < 6; i++) g.shoot(u, t, { kind: 'bullet', damage: a.power / 6, speed: 2200, range: a.reach, spread: 0.075, color: 0xffb050, silent: i > 0 }); } },
        secondary: { id: 'aegis', name: 'Aegis Link', short: 'Aegis', description: 'Absorbs 40 damage for the ally who needs it most.', target: 'ally', cooldown: 15, duration: 3, range: 620, selfOk: true,
            cast: (g, u, t, a) => { t.ent.addBuff({ id: 'shielded', name: 'Shielded', duration: a.time + 2, shield: 40 * (1 + (a.level - 1) * 0.25), color: 0x4db8ff }); g.fx('shield', { ent: t.ent }); g.fx('beam', { from: u, to: t.ent, color: 0x4db8ff }); } },
        ability1: { id: 'ghost_screen', name: 'Ghost Screen', short: 'Ghost', description: 'Hides you and nearby allies for 4 seconds.', target: 'self', cooldown: 40, duration: 4, range: 320,
            cast: (g, u, t, a) => g.cloakAllies(u, a) },
        ability2: { id: 'skyhammer', name: 'Skyhammer', short: 'Hammer', description: 'Bombards an area after a short delay.', target: 'ground', cooldown: 55, damage: 55, range: 1100, radius: 190,
            cast: (g, u, t, a) => g.orbitalStrike(u, t, a) }
    }
};

const MonsterAbilities = {
    cindermaw: {
        primary: { id: 'rend', name: 'Rending Claws', short: 'Rend', description: 'Sweeping melee blows.', target: 'aim', cooldown: 0.7, damage: 12, range: 74, cast: (g, u, t, a) => g.melee(u, a, 1.1) },
        ability1: { id: 'slab_toss', name: 'Slab Toss', short: 'Slab', description: 'Tears up a boulder and hurls it.', target: 'ground', cooldown: 10, damage: 28, range: 1100, radius: 120,
            cast: (g, u, t, a) => g.lob(u, t, { kind: 'boulder', damage: a.power, blast: a.radius, r: 22, color: 0x9a8870 }) },
        ability2: { id: 'crater_dive', name: 'Crater Dive', short: 'Dive', description: 'Leaps to a spot and craters it.', target: 'ground', cooldown: 14, damage: 32, range: 760, radius: 170,
            cast: (g, u, t, a) => g.leap(u, t, a) },
        ability3: { id: 'furnace_breath', name: 'Furnace Breath', short: 'Furnace', description: 'Cone of flame that sets hunters alight.', target: 'aim', cooldown: 12, damage: 22, range: 340,
            cast: (g, u, t, a) => g.breath(u, a) },
        ability4: { id: 'stampede', name: 'Stampede', short: 'Trample', description: 'Tramples through anything in the way.', target: 'aim', cooldown: 16, damage: 18, range: 700,
            cast: (g, u, t, a) => g.rush(u, t, { kind: 'charge', speed: 900, dist: a.reach, damage: a.power, knock: 420 }) }
    },
    stormveil: {
        primary: { id: 'arc_lance', name: 'Arc Lance', short: 'Lance', description: 'Ranged bolt of electricity.', target: 'aim', cooldown: 0.9, damage: 10, range: 1200,
            cast: (g, u, t, a) => g.shoot(u, t, { kind: 'orb', damage: a.power, speed: 1150, range: a.reach, r: 13, color: 0x5fe8ff }) },
        ability1: { id: 'seekers', name: 'Seeker Sparks', short: 'Seekers', description: 'Three mines that hunt down hunters.', target: 'self', cooldown: 12, damage: 16, duration: 10,
            cast: (g, u, t, a) => g.releaseMines(u, a) },
        ability2: { id: 'thunderfall', name: 'Thunderfall', short: 'Thunder', description: 'Repeated strikes across an area.', target: 'ground', cooldown: 16, damage: 38, range: 1000, radius: 230, duration: 2.4,
            cast: (g, u, t, a) => g.lightningStorm(u, t, a) },
        ability3: { id: 'static_burst', name: 'Static Burst', short: 'Static', description: 'Discharges energy all around you.', target: 'self', cooldown: 10, damage: 24, range: 260,
            cast: (g, u, t, a) => g.pulse(u, a, 0x7a9cff) },
        ability4: { id: 'undertow', name: 'Undertow', short: 'Drag', description: 'Drags hunters into one spot.', target: 'ground', cooldown: 20, damage: 0, range: 900, radius: 330, duration: 2.5,
            cast: (g, u, t, a) => g.vortex(u, t, a) }
    },
    duskreaver: {
        primary: { id: 'twin_scythes', name: 'Twin Scythes', short: 'Scythes', description: 'Rapid slashes.', target: 'aim', cooldown: 0.5, damage: 10, range: 66, cast: (g, u, t, a) => g.melee(u, a, 1.0) },
        ability1: { id: 'blink_rupture', name: 'Blink Rupture', short: 'Blink', description: 'Teleports and detonates on arrival.', target: 'ground', cooldown: 8, damage: 30, range: 720, radius: 150,
            cast: (g, u, t, a) => g.warp(u, t, a) },
        ability2: { id: 'night_snare', name: 'Night Snare', short: 'Snare', description: 'Snatches a hunter and drags them to you.', target: 'aim', cooldown: 16, damage: 14, range: 800,
            cast: (g, u, t, a) => g.grab(u, t, a, 0xd060ff) },
        ability3: { id: 'umbral_frenzy', name: 'Umbral Frenzy', short: 'Frenzy', description: 'Damage field and double attack speed.', target: 'self', cooldown: 24, damage: 10, duration: 3, range: 260,
            cast: (g, u, t, a) => g.supernova(u, a) },
        ability4: { id: 'false_shadow', name: 'False Shadow', short: 'Shadow', description: 'Sends out a double while you vanish.', target: 'self', cooldown: 28, duration: 4,
            cast: (g, u, t, a) => g.decoy(u, a) }
    },
    cragback: {
        primary: { id: 'boulder_fists', name: 'Boulder Fists', short: 'Fists', description: 'Slow, brutal blows.', target: 'aim', cooldown: 1.1, damage: 18, range: 86, cast: (g, u, t, a) => g.melee(u, a, 1.3) },
        ability1: { id: 'magma_spit', name: 'Magma Spit', short: 'Magma', description: 'Leaves a burning pool.', target: 'ground', cooldown: 12, damage: 24, range: 1000, radius: 130, duration: 4,
            cast: (g, u, t, a) => g.lob(u, t, { kind: 'lava', damage: a.power, blast: a.radius, r: 18, color: 0xff5a1a, pool: a.time }) },
        ability2: { id: 'upheaval', name: 'Upheaval', short: 'Heave', description: 'Raises a wall to split the team.', target: 'ground', cooldown: 18, damage: 0, range: 600, duration: 6,
            cast: (g, u, t, a) => g.rockWall(u, t, a) },
        ability3: { id: 'barb_lash', name: 'Barbed Lash', short: 'Lash', description: 'Yanks a hunter into reach.', target: 'aim', cooldown: 14, damage: 12, range: 820,
            cast: (g, u, t, a) => g.grab(u, t, a, 0xff7a6a) },
        ability4: { id: 'landslide', name: 'Landslide', short: 'Slide', description: 'Curls up and flattens everyone in the way.', target: 'aim', cooldown: 10, damage: 16, range: 1000,
            cast: (g, u, t, a) => g.rush(u, t, { kind: 'roll', speed: 640, dist: a.reach, damage: a.power, knock: 340 }) }
    }
};

function createAbilities(defs) {
    const out = {};
    for (const key in defs) out[key] = new Ability(defs[key]);
    return out;
}
