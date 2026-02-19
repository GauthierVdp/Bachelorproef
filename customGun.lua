-- Basis Instellingen
SWEP.PrintName          = "Pro Recoil Rifle"
SWEP.Spawnable          = true
SWEP.ViewModel          = "models/weapons/c_smg1.mdl"
SWEP.WorldModel         = "models/weapons/w_smg1.mdl"
SWEP.UseHands           = true

SWEP.Primary.ClipSize       = 30
SWEP.Primary.DefaultClip    = 60
SWEP.Primary.Automatic      = true
SWEP.Primary.Ammo           = "Smg1"
SWEP.Primary.Delay          = 0.09 -- Iets sneller vuren

-- Recoil Logica Variabelen
SWEP.ShotCount = 0
SWEP.LastShotTime = 0

-- Hier definieer je het patroon voor alle 30 kogels {omhoog/omlaag, links/rechts}
-- Negatieve X = Omhoog, Positieve Y = Links, Negatieve Y = Rechts
local recoilPattern = {
    {x = -1.0, y = 0.1}, {x = -1.2, y = -0.1}, {x = -1.5, y = 0.2}, -- Eerste 3
    {x = -1.8, y = 0.5}, {x = -2.0, y = 0.8}, {x = -2.2, y = 1.2},  -- Trekt naar links
    {x = -2.0, y = 1.5}, {x = -1.5, y = 1.0}, {x = -1.0, y = 0.0},  -- Switcht naar het midden
    {x = -0.5, y = -1.0}, {x = -0.5, y = -1.5}, {x = -0.5, y = -2.0}, -- Trekt hard naar rechts
    {x = -0.2, y = -1.5}, {x = -0.1, y = -0.5}, {x = 0.0, y = 0.5},  -- Stabiliseert onderin
}
-- (Voor de overige kogels vullen we dit hieronder automatisch aan in de code)

function SWEP:PrimaryAttack()
    if not self:CanPrimaryAttack() then return end

    -- Reset patroon als je stopt met vuren (langer dan 0.3 sec rust)
    if CurTime() - self.LastShotTime > 0.3 then
        self.ShotCount = 0
    end

    self.ShotCount = self.ShotCount + 1
    self.LastShotTime = CurTime()

    -- Kogel afvuren
    local bullet = {}
    bullet.Num = 1
    bullet.Src = self.Owner:GetShootPos()
    bullet.Dir = self.Owner:GetAimVector()
    bullet.Spread = Vector(0.015, 0.015, 0) -- Een beetje basis-spread
    bullet.Damage = 20
    self:ShootBullet(bullet)

    -- Recoil toepassen
    if SERVER or (CLIENT and IsFirstTimePredicted()) then
        -- Pak het patroon uit de tabel, of gebruik de laatste waarde als we boven de 15 zijn
        local recoil = recoilPattern[self.ShotCount] or recoilPattern[#recoilPattern]
        
        -- Pas de camera beweging toe
        self.Owner:ViewPunch(Angle(recoil.x, recoil.y, 0))
    end

    -- Geluid en Animatie
    self:EmitSound("Weapon_SMG1.Single")
    self:ShootEffects()
    self:TakePrimaryAmmo(1)
    self:SetNextPrimaryFire(CurTime() + self.Primary.Delay)
end

function SWEP:Reload()
    self:DefaultReload(ACT_VM_RELOAD)
    self.ShotCount = 0 -- Reset teller bij herladen
end