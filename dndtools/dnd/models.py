# -*- coding: utf-8 -*-

from PIL import Image
from datetime import date
from django.contrib.auth.models import User
from django.db import models, transaction
from django.urls import reverse
from django.utils.translation import gettext_lazy as _
from django.utils.translation import pgettext, pgettext_lazy

from dnd.utilities import update_html_cache_attributes


class DndEdition(models.Model):
    name = models.CharField(
        max_length=32,
        db_index=True,
    )
    system = models.CharField(
        max_length=16,
    )
    slug = models.SlugField(
        max_length=32,
        unique=True,
    )
    core = models.BooleanField()

    class Meta:
        ordering = ['name', ]

    def __str__(self):
        return self.name

    @models.permalink
    def get_absolute_url(self):
        return (
            'edition_detail', (),
            {
                'edition_slug': self.slug,
                'edition_id': self.id,
            }
        )

    @models.permalink
    def get_absolute_url_mobile(self):
        return (
            'edition_detail_mobile', (),
            {
                'edition_slug': self.slug,
                'edition_id': self.id,
            }
        )


class Rulebook(models.Model):
    PUBLICATION_TYPES = (
        ('core', _('Core rulebook')),
        ('setting', _('Campaign setting')),
        ('setting_guide', _('Setting guide')),
        ('sourcebook', _('Rules sourcebook')),
        ('adventure', _('Adventure')),
        ('periodical', _('Magazine or web article')),
    )
    dnd_edition = models.ForeignKey(
        DndEdition,
    )
    name = models.CharField(
        max_length=128,
        db_index=True,
    )
    abbr = models.CharField(
        max_length=7,
    )
    description = models.TextField(
        blank=True,
    )
    publication_type = models.CharField(
        max_length=16, choices=PUBLICATION_TYPES, blank=True,
    )
    isbn = models.CharField(max_length=17, blank=True)
    authors = models.CharField(max_length=255, blank=True)
    cover_artist = models.CharField(max_length=120, blank=True)
    publisher = models.CharField(max_length=120, blank=True)
    pages = models.PositiveSmallIntegerField(null=True, blank=True)
    format = models.CharField(max_length=40, blank=True)
    bibliography_url = models.URLField(max_length=255, blank=True)
    year = models.CharField(
        max_length=4,
        null=True,
        blank=True,
    )
    published = models.DateField(
        null=True,
        blank=True,
        help_text='Use 1 is day is not known and January if month is.',
    )
    image = models.ImageField(
        upload_to='rulebook',
        blank=True,
        null=True,
        help_text='200px * ~250px please.'
    )
    official_url = models.URLField(
        max_length=255,
        blank=True,
    )
    slug = models.SlugField(
        max_length=128,
        unique=True,
    )

    class Meta:
        ordering = ['name', ]

    def __str__(self):
        return self.name

    @property
    def publication_year(self):
        if self.year and self.year.isdigit() and len(self.year) == 4:
            year = int(self.year)
            if 1974 <= year <= date.today().year:
                return self.year
        return self.published.year if self.published else None

    @models.permalink
    def get_absolute_url(self):
        return (
            'rulebook_detail', (),
            {
                'edition_slug': self.dnd_edition.slug,
                'edition_id': self.dnd_edition.id,
                'rulebook_slug': self.slug,
                'rulebook_id': self.id,
            }
        )

    @models.permalink
    def get_absolute_url_mobile(self):
        return (
            'rulebook_detail_mobile', (),
            {
                'edition_slug': self.dnd_edition.slug,
                'edition_id': self.dnd_edition.id,
                'rulebook_slug': self.slug,
                'rulebook_id': self.id,
            }
        )


class CharacterClass(models.Model):
    name = models.CharField(
        max_length=64,
        db_index=True,
    )
    slug = models.SlugField(
        max_length=64,
        unique=True,
    )
    prestige = models.BooleanField()

    short_description = models.TextField(
        blank=True,
        help_text='Textile enabled!',
    )
    short_description_html = models.TextField(
        editable=False,
        blank=True,
    )

    class Meta:
        ordering = ['name', ]

    def save(self, *args, **kwargs):
        update_html_cache_attributes(self, 'short_description')
        super(CharacterClass, self).save(*args, **kwargs)

    def __str__(self):
        return self.name

    @models.permalink
    def get_absolute_url(self):
        return (
            'character_class_detail', (),
            {
                'character_class_slug': self.slug,
            }
        )

    @models.permalink
    def get_absolute_url_mobile(self):
        return (
            'character_class_detail_mobile', (),
            {
                'character_class_slug': self.slug,
            }
        )


class CharacterClassVariant(models.Model):
    character_class = models.ForeignKey(
        CharacterClass,
    )
    rulebook = models.ForeignKey(
        Rulebook,
    )
    page = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
    )
    skill_points = models.PositiveSmallIntegerField(
        blank=True,
        null=True,
        help_text='X + Int modifier',
    )
    class_skills = models.ManyToManyField(
        'Skill',
        blank=True,
    )
    requirements = models.TextField(
        blank=True,
        help_text='Textile enabled! ONLY other requirements than BAB, Skills, Feats, Races',
    )
    requirements_html = models.TextField(
        editable=False,
        blank=True,
    )
    required_bab = models.PositiveSmallIntegerField(
        blank=True,
        null=True,
        help_text='Results in Base Attack Bonus: +x',
    )
    class_features = models.TextField(
        blank=True,
        help_text='Textile enabled!',
    )
    class_features_html = models.TextField(
        editable=False,
        blank=True,
    )
    hit_die = models.PositiveSmallIntegerField(
        help_text='For d4 write 4 etc.',
        blank=True,
        null=True,
    )
    alignment = models.CharField(
        blank=True,
        max_length=256,
    )
    starting_gold = models.CharField(
        blank=True,
        max_length=32,
        help_text='Do NOT use gold from Starting package! That amount is reduced by other equipment used. Check p. 111 '
                  'in PHB for more info. Do not put in Average gold amount.'
    )

    advancement = models.TextField(
        blank=True,
        help_text='Textile enabled! (bit.ly/JigkFt)',
    )
    advancement_html = models.TextField(
        editable=False,
        blank=True,
    )

    class Meta:
        unique_together = (("character_class", "rulebook",))
        ordering = ['character_class__name', ]

    def save(self, *args, **kwargs):
        update_html_cache_attributes(self, 'requirements', 'advancement', 'class_features')
        super(CharacterClassVariant, self).save(*args, **kwargs)

    def __str__(self):
        return "%s variant (%s)" % (self.character_class.name, self.rulebook.name)

    @models.permalink
    def get_absolute_url(self):
        return (
            'character_class_variant_detail', (),
            {
                'rulebook_slug': self.rulebook.slug,
                'rulebook_id': self.rulebook.id,
                'character_class_slug': self.character_class.slug
            }
        )

    @models.permalink
    def get_absolute_url_mobile(self):
        return (
            'character_class_variant_detail_mobile', (),
            {
                'rulebook_slug': self.rulebook.slug,
                'rulebook_id': self.rulebook.id,
                'character_class_slug': self.character_class.slug
            }
        )


class CharacterClassVariantRequiresRace(models.Model):
    character_class_variant = models.ForeignKey(
        CharacterClassVariant,
        related_name='required_races',
    )
    race = models.ForeignKey(
        'Race',
    )
    extra = models.CharField(
        blank=True,
        max_length=32
    )
    text_before = models.CharField(
        blank=True,
        max_length=64,
        help_text='Displayed before Race, no parenthesis! Use to create "or", "and" etc.',
    )
    text_after = models.CharField(
        blank=True,
        max_length=64,
        help_text='Displayed after Race, no parenthesis! Use to create "or", "and" etc.',
    )
    remove_comma = models.BooleanField(
        help_text='Removes comma before Race! Use to create "or", "and" etc.',
    )

    def __str__(self):
        return '%s → %s' % (self.character_class_variant, self.race)


class CharacterClassVariantRequiresFeat(models.Model):
    character_class_variant = models.ForeignKey(
        CharacterClassVariant,
        related_name='required_feats',
    )
    feat = models.ForeignKey(
        'Feat',
    )
    extra = models.CharField(
        blank=True,
        max_length=32
    )
    text_before = models.CharField(
        blank=True,
        max_length=64,
        help_text='Displayed before Feat, no parenthesis! Use to create "or", "and" etc.',
    )
    text_after = models.CharField(
        blank=True,
        max_length=64,
        help_text='Displayed after Feat, no parenthesis! Use to create "or", "and" etc.',
    )
    remove_comma = models.BooleanField(
        help_text='Removes comma before Feat! Use to create "or", "and" etc.',
    )

    def __str__(self):
        return '%s → %s' % (self.character_class_variant, self.feat)


class CharacterClassVariantRequiresSkill(models.Model):
    character_class_variant = models.ForeignKey(
        CharacterClassVariant,
        related_name='required_skills',
    )
    skill = models.ForeignKey(
        'Skill',
    )
    ranks = models.PositiveSmallIntegerField(

    )

    extra = models.CharField(
        blank=True,
        max_length=32
    )
    text_before = models.CharField(
        blank=True,
        max_length=64,
        help_text='Displayed before Skill, no parenthesis! Use to create "or", "and" etc.',
    )
    text_after = models.CharField(
        blank=True,
        max_length=64,
        help_text='Displayed after Skill, no parenthesis! Use to create "or", "and" etc.',
    )
    remove_comma = models.BooleanField(
        help_text='Removes comma before Skill! Use to create "or", "and" etc.',
    )

    def __str__(self):
        return '%s → %s (%s ranks)' % (self.character_class_variant, self.skill, self.ranks)


class Deity(models.Model):
    name = models.CharField(
        max_length=64,
        unique=True,
    )
    slug = models.SlugField(
        max_length=64,
        unique=True,
    )

    description = models.TextField(
        blank=True,
        help_text='Textile enabled!',
    )
    description_html = models.TextField(
        editable=False,
        blank=True,
    )

    alignment = models.CharField(
        max_length=2,
        blank=True,
        help_text='CG, LE, N, ...'
    )

    favored_weapon = models.ForeignKey(
        'Item',
        blank=True,
        null=True,
    )

    class Meta:
        ordering = ['name', ]
        verbose_name_plural = 'deities'

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        update_html_cache_attributes(self, 'description')
        super(Deity, self).save(*args, **kwargs)

    @models.permalink
    def get_absolute_url(self):
        return (
            'deity_detail', (),
            {
                'deity_slug': self.slug,
            }
        )

    @models.permalink
    def get_absolute_url_mobile(self):
        return (
            'deity_detail_mobile', (),
            {
                'deity_slug': self.slug,
            }
        )


class Domain(models.Model):
    name = models.CharField(
        max_length=64,
        unique=True,
    )
    slug = models.SlugField(
        max_length=64,
        unique=True,
    )

    class Meta:
        ordering = ['name', ]

    def __str__(self):
        return self.name

    @models.permalink
    def get_absolute_url(self):
        return (
            'spell_domain_detail', (),
            {
                'spell_domain_slug': self.slug,
            }
        )

    @models.permalink
    def get_absolute_url_mobile(self):
        return (
            'spell_domain_detail_mobile', (),
            {
                'spell_domain_slug': self.slug,
            }
        )


class DomainVariant(models.Model):
    domain = models.ForeignKey(
        Domain,
    )

    rulebook = models.ForeignKey(
        Rulebook,
    )
    page = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
    )
    deities_text = models.CharField(
        max_length=128,
        blank=True,
        help_text='If deities is not an enumeration but some text.',
    )

    deities = models.ManyToManyField(
        to=Deity,
        blank=True,
        related_name='primary_domains',
        help_text='Also sometimes called "Core domains"',
    )

    other_deities = models.ManyToManyField(
        to=Deity,
        blank=True,
        related_name='other_domains',
    )

    requirement = models.CharField(
        max_length=64,
        blank=True,
    )

    granted_power = models.TextField(
        blank=True,
        help_text='Textile enabled!',
    )
    granted_power_html = models.TextField(
        editable=False,
        blank=True,
    )

    granted_power_type = models.CharField(
        max_length=8,
        blank=True,
        help_text='Something like "Su" for supernaturals etc. Leave blank if nothing is in the book.'
    )

    def __str__(self):
        return "%s variant (%s)" % (self.domain.name, self.rulebook.name)

    def save(self, *args, **kwargs):
        update_html_cache_attributes(self, 'granted_power')
        super(DomainVariant, self).save(*args, **kwargs)

    @models.permalink
    def get_absolute_url(self):
        return (
            'spell_variant_domain_detail', (),
            {
                'rulebook_slug': self.rulebook.slug,
                'rulebook_id': self.rulebook.id,
                'spell_domain_slug': self.domain.slug
            }
        )

    @models.permalink
    def get_absolute_url_mobile(self):
        return (
            'spell_variant_domain_detail_mobile', (),
            {
                'rulebook_slug': self.rulebook.slug,
                'rulebook_id': self.rulebook.id,
                'spell_domain_slug': self.domain.slug
            }
        )


class SpellDescriptor(models.Model):
    name = models.CharField(
        max_length=64,
        unique=True,
        db_index=True,
    )
    slug = models.SlugField(
        max_length=64,
        unique=True,
    )

    class Meta:
        ordering = ['name', ]

    def __str__(self):
        return self.name

    @models.permalink
    def get_absolute_url(self):
        return (
            'spell_descriptor_detail', (),
            {
                'spell_descriptor_slug': self.slug,
            }
        )

    @models.permalink
    def get_absolute_url_mobile(self):
        return (
            'spell_descriptor_detail_mobile', (),
            {
                'spell_descriptor_slug': self.slug,
            }
        )


class SpellSchool(models.Model):
    name = models.CharField(
        max_length=32,
        unique=True,
    )
    slug = models.SlugField(
        max_length=32,
        unique=True,
    )

    class Meta:
        ordering = ['name', ]

    def __str__(self):
        return self.name

    @models.permalink
    def get_absolute_url(self):
        return (
            'spell_school_detail', (),
            {
                'spell_school_slug': self.slug,
            }
        )

    @models.permalink
    def get_absolute_url_mobile(self):
        return (
            'spell_school_detail_mobile', (),
            {
                'spell_school_slug': self.slug,
            }
        )


class SpellSubSchool(models.Model):
    name = models.CharField(
        max_length=32,
        unique=True,
    )
    slug = models.SlugField(
        max_length=32,
        unique=True,
    )

    class Meta:
        ordering = ['name', ]

    def __str__(self):
        return self.name

    @models.permalink
    def get_absolute_url(self):
        return (
            'spell_sub_school_detail', (),
            {
                'spell_sub_school_slug': self.slug,
            }
        )

    @models.permalink
    def get_absolute_url_mobile(self):
        return (
            'spell_sub_school_detail_mobile', (),
            {
                'spell_sub_school_slug': self.slug,
            }
        )


class Spell(models.Model):
    added = models.DateTimeField(
        auto_now_add=True,
    )
    rulebook = models.ForeignKey(
        Rulebook,
    )
    page = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
    )
    name = models.CharField(
        max_length=64,
        db_index=True,
    )
    slug = models.SlugField(
        max_length=64,
    )
    school = models.ForeignKey(
        SpellSchool,
    )
    sub_school = models.ForeignKey(
        SpellSubSchool,
        null=True,
        blank=True,
    )
    descriptors = models.ManyToManyField(
        SpellDescriptor,
        blank=True,
    )
    class_levels = models.ManyToManyField(
        CharacterClass,
        through='SpellClassLevel',
    )
    domain_levels = models.ManyToManyField(
        Domain,
        through='SpellDomainLevel',
    )
    verbal_component = models.BooleanField()
    somatic_component = models.BooleanField()
    material_component = models.BooleanField()
    arcane_focus_component = models.BooleanField()
    divine_focus_component = models.BooleanField()
    xp_component = models.BooleanField()
    meta_breath_component = models.BooleanField()
    true_name_component = models.BooleanField()

    extra_components = models.CharField(
        max_length=256,
        null=True,
        blank=True,
        help_text='Extra obscure components like Archon, Eldarin etc. Comma separated.',
    )

    casting_time = models.CharField(
        max_length=256,
        null=True,
        blank=True,
    )
    # noinspection PyShadowingBuiltins
    range = models.CharField(
        max_length=256,
        null=True,
        blank=True,
    )
    target = models.CharField(
        max_length=256,
        null=True,
        blank=True,
    )
    effect = models.CharField(
        max_length=256,
        null=True,
        blank=True,
    )
    area = models.CharField(
        max_length=256,
        null=True,
        blank=True,
    )
    duration = models.CharField(
        max_length=256,
        null=True,
        blank=True,
    )
    saving_throw = models.CharField(
        max_length=128,
        null=True,
        blank=True,
    )
    spell_resistance = models.CharField(
        max_length=64,
        null=True,
        blank=True,
    )

    description = models.TextField(
        help_text='Textile enabled!',
    )
    description_html = models.TextField(
        editable=False,
        blank=True,
    )

    corrupt_component = models.BooleanField(
        help_text='Corrupt spells are special spells described in p. 77-78 of Book of Vile Darkness.',
        default=False,
    )
    corrupt_level = models.PositiveSmallIntegerField(
        help_text='Level of corrupt spells (as they are not binded to any class)',
        null=True,
        blank=True,
    )

    verified = models.BooleanField(
        default=False,
    )
    verified_author = models.ForeignKey(
        to=User,
        blank=True,
        null=True,
    )
    verified_time = models.DateTimeField(
        blank=True,
        null=True,
    )

    class Meta:
        unique_together = (("name", "rulebook",))
        ordering = ['name', ]

    def save(self, *args, **kwargs):
        update_html_cache_attributes(self, 'description')
        super(Spell, self).save(*args, **kwargs)

    def __str__(self):
        return self.name

    @models.permalink
    def get_absolute_url(self):
        return (
            'spell_detail', (),
            {
                'spell_slug': self.slug,
                'spell_id': self.id,
                'rulebook_slug': self.rulebook.slug,
                'rulebook_id': self.rulebook.id,
            }
        )

    @models.permalink
    def get_absolute_url_mobile(self):
        return (
            'spell_detail_mobile', (),
            {
                'spell_slug': self.slug,
                'spell_id': self.id,
                'rulebook_slug': self.rulebook.slug,
                'rulebook_id': self.rulebook.id,
            }
        )


class SpellClassLevel(models.Model):
    character_class = models.ForeignKey(
        CharacterClass,
    )
    spell = models.ForeignKey(
        Spell,
    )
    level = models.PositiveSmallIntegerField()
    extra = models.CharField(
        max_length=32,
        blank=True,
    )

    class Meta:
        ordering = ['spell', 'level', ]
        unique_together = (("character_class", "spell",))

    def __str__(self):
        return '%s — %s %s' % (self.spell, self.character_class, self.level)


class SpellDomainLevel(models.Model):
    domain = models.ForeignKey(
        Domain,
    )
    spell = models.ForeignKey(
        Spell,
    )
    level = models.PositiveSmallIntegerField()
    extra = models.CharField(
        max_length=32,
        blank=True,
    )

    class Meta:
        ordering = ['spell', 'level', ]
        unique_together = (("domain", "spell",))

    def __str__(self):
        return '%s — %s %s' % (self.spell, self.domain, self.level)


class FeatCategory(models.Model):
    name = models.CharField(
        max_length=32,
        unique=True,
    )
    slug = models.SlugField(
        max_length=32,
        unique=True,
    )

    class Meta:
        ordering = ['name', ]
        verbose_name_plural = 'feat categories'

    def __str__(self):
        return self.name

    @models.permalink
    def get_absolute_url(self):
        return (
            'feat_category_detail', (),
            {
                'category_slug': self.slug,
            }
        )

    @models.permalink
    def get_absolute_url_mobile(self):
        return (
            'feat_category_detail_mobile', (),
            {
                'category_slug': self.slug,
            }
        )


class Skill(models.Model):
    required_by_feats = models.ManyToManyField(
        'Feat',
        through='FeatRequiresSkill',
    )

    name = models.CharField(
        max_length=64,
        unique=True,
    )
    base_skill = models.CharField(
        max_length=4,
    )

    slug = models.SlugField(
        max_length=64,
        unique=True,
    )

    trained_only = models.BooleanField()
    armor_check_penalty = models.BooleanField()

    class Meta:
        ordering = ['name', ]

    def __str__(self):
        return self.name

    @models.permalink
    def get_absolute_url(self):
        return (
            'skill_detail', (),
            {
                'skill_slug': self.slug,
            }
        )

    @models.permalink
    def get_absolute_url_mobile(self):
        return (
            'skill_detail_mobile', (),
            {
                'skill_slug': self.slug,
            }
        )


class SkillVariant(models.Model):
    skill = models.ForeignKey(
        Skill,
    )
    rulebook = models.ForeignKey(
        Rulebook,
    )
    page = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
    )

    description = models.TextField(
        blank=True,
        help_text='Textile enabled!',
    )
    description_html = models.TextField(
        editable=False,
        blank=True,
    )

    check_text = models.TextField(
        blank=True,
        help_text='Textile enabled!',
        db_column='check',
    )
    check_html = models.TextField(
        editable=False,
        blank=True,
    )

    action = models.TextField(
        blank=True,
        help_text='Textile enabled!',
    )
    action_html = models.TextField(
        editable=False,
        blank=True,
    )

    try_again = models.TextField(
        blank=True,
        help_text='Textile enabled!',
    )
    try_again_html = models.TextField(
        editable=False,
        blank=True,
    )

    special = models.TextField(
        blank=True,
        help_text='Textile enabled!',
    )
    special_html = models.TextField(
        editable=False,
        blank=True,
    )

    synergy = models.TextField(
        blank=True,
        help_text='Textile enabled!',
    )
    synergy_html = models.TextField(
        editable=False,
        blank=True,
    )

    restriction = models.TextField(
        blank=True,
        help_text='Textile enabled!',
    )
    restriction_html = models.TextField(
        editable=False,
        blank=True,
    )

    untrained = models.TextField(
        blank=True,
        help_text='Textile enabled!',
    )
    untrained_html = models.TextField(
        editable=False,
        blank=True,
    )

    class Meta:
        unique_together = (("skill", "rulebook",))

    def save(self, *args, **kwargs):
        update_html_cache_attributes(self, 'description', ('check_text', 'check_html'), 'action',
                                     'try_again', 'special', 'synergy', 'restriction', 'untrained')
        super(SkillVariant, self).save(*args, **kwargs)

    def __str__(self):
        return "%s variant (%s)" % (self.skill.name, self.rulebook.name)

    @models.permalink
    def get_absolute_url(self):
        return (
            'skill_variant_detail', (),
            {
                'rulebook_slug': self.rulebook.slug,
                'rulebook_id': self.rulebook.id,
                'skill_slug': self.skill.slug
            }
        )

    @models.permalink
    def get_absolute_url_mobile(self):
        return (
            'skill_variant_detail_mobile', (),
            {
                'rulebook_slug': self.rulebook.slug,
                'rulebook_id': self.rulebook.id,
                'skill_slug': self.skill.slug
            }
        )


class SpecialFeatPrerequisite(models.Model):
    name = models.CharField(
        max_length=64,
        unique=True,
    )
    print_format = models.CharField(
        max_length=64,
    )

    class Meta:
        ordering = ['name', ]

    def __str__(self):
        return self.name


class Feat(models.Model):
    rulebook = models.ForeignKey(
        Rulebook,
    )

    feat_categories = models.ManyToManyField(
        FeatCategory,
    )
    special_feat_prerequisites = models.ManyToManyField(
        SpecialFeatPrerequisite,
        through='FeatSpecialFeatPrerequisite',
    )

    name = models.CharField(
        max_length=64,
        db_index=True,
    )

    description = models.TextField(
        help_text='Textile enabled!',
    )
    benefit = models.TextField(
        help_text='Textile enabled!',
    )
    special = models.TextField(
        blank=True,
        help_text='Textile enabled!',
    )
    normal = models.TextField(
        blank=True,
        help_text='Textile enabled!',
    )

    page = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
    )
    slug = models.SlugField(
        max_length=64,
    )

    # textile cache
    description_html = models.TextField(
        editable=False,
        blank=True,
    )
    benefit_html = models.TextField(
        editable=False,
        blank=True,
    )
    special_html = models.TextField(
        editable=False,
        blank=True,
    )
    normal_html = models.TextField(
        editable=False,
        blank=True,
    )

    class Meta:
        ordering = ['name', ]

    def save(self, *args, **kwargs):
        update_html_cache_attributes(self, 'description', 'benefit', 'special', 'normal')
        super(Feat, self).save(*args, **kwargs)

    def __str__(self):
        return self.name

    @models.permalink
    def get_absolute_url(self):
        return (
            'feat_detail', (),
            {
                'feat_slug': self.slug,
                'feat_id': self.id,
                'rulebook_slug': self.rulebook.slug,
                'rulebook_id': self.rulebook.id,
            }
        )

    @models.permalink
    def get_absolute_url_mobile(self):
        return (
            'feat_detail_mobile', (),
            {
                'feat_slug': self.slug,
                'feat_id': self.id,
                'rulebook_slug': self.rulebook.slug,
                'rulebook_id': self.rulebook.id,
            }
        )


class TextFeatPrerequisite(models.Model):
    feat = models.ForeignKey(
        Feat,
    )
    text = models.CharField(
        max_length=256,
    )

    class Meta:
        ordering = ['text']

    def __str__(self):
        return '%s → %s' % (self.feat, self.text)


class FeatSpecialFeatPrerequisite(models.Model):
    feat = models.ForeignKey(
        Feat,
    )
    special_feat_prerequisite = models.ForeignKey(
        SpecialFeatPrerequisite,
    )
    value_1 = models.CharField(
        max_length=256,
        blank=True,
    )
    value_2 = models.CharField(
        max_length=256,
        blank=True,
    )

    def format_value(self, pattern=None):
        if pattern is None:
            pattern = self.special_feat_prerequisite.print_format
        try:
            if self.value_2 is None or self.value_2 == '':
                return pattern % self.value_1

            return pattern % (self.value_1, self.value_2)
        except TypeError:
            return pattern

    def localized_value(self):
        return self.format_value(pgettext('typed feat prerequisite', self.special_feat_prerequisite.print_format))

    def __str__(self):
        return '%s → %s' % (self.feat, self.format_value())


class FeatRequiresFeat(models.Model):
    source_feat = models.ForeignKey(
        Feat,
        related_name='required_feats',
    )
    required_feat = models.ForeignKey(
        Feat,
        related_name='required_by_feats',
    )
    additional_text = models.CharField(
        max_length=64,
        blank=True,
    )

    def __str__(self):
        return '%s → %s' % (self.source_feat, self.required_feat)


class FeatRequiresSkill(models.Model):
    feat = models.ForeignKey(
        Feat,
        related_name='required_skills',
    )
    skill = models.ForeignKey(
        Skill,
    )
    extra = models.CharField(
        blank=True,
        max_length=32
    )
    min_rank = models.PositiveSmallIntegerField()

    def __str__(self):
        return '%s → %s (%s ranks)' % (self.feat, self.skill, self.min_rank)


class Language(models.Model):
    name = models.CharField(
        max_length=64,
    )

    slug = models.SlugField(
        max_length=32,
        unique=True,
    )

    description = models.TextField(
        blank=True,
        help_text='Textile enabled!',
    )
    description_html = models.TextField(
        editable=False,
        blank=True,
    )

    def save(self, *args, **kwargs):
        update_html_cache_attributes(self, 'description')
        super(Language, self).save(*args, **kwargs)

    class Meta:
        ordering = ['name', ]

    def __str__(self):
        return self.name

    @models.permalink
    def get_absolute_url(self):
        return (
            'language_detail', (),
            {
                'language_slug': self.slug,
            }
        )

    @models.permalink
    def get_absolute_url_mobile(self):
        return (
            'language_detail_mobile', (),
            {
                'language_slug': self.slug,
            }
        )


class RaceSize(models.Model):
    name = models.CharField(
        max_length=32,
        db_index=True,
    )
    order = models.PositiveSmallIntegerField()
    description = models.TextField(
        blank=True,
    )

    class Meta:
        ordering = ['order', ]

    def __str__(self):
        return self.name


SPACE_REACH_CHOICES = (
    (0, 0),
    (5, 5),
    (10, 10),
    (15, 15),
    (20, 20),
    (25, 25),
    (30, 30),
    (35, 35),
    (40, 40),
    (45, 45),
    (50, 50),
    (55, 55),
    (60, 60),
)


class RaceSpeedType(models.Model):
    name = models.CharField(
        max_length=32,
        db_index=True,
    )
    extra = models.CharField(
        max_length=32,
        blank=True,
        null=True,
    )

    class Meta:
        ordering = ['name', 'extra']

    def __str__(self):
        if self.extra:
            return "%s (%s)" % (self.name, self.extra)
        return self.name


class MonsterType(models.Model):
    name = models.CharField(
        max_length=32,
        db_index=True,
    )
    slug = models.SlugField(
        max_length=32,
        unique=True,
    )

    class Meta:
        ordering = ['name', ]

    def __str__(self):
        return self.name

    @models.permalink
    def get_absolute_url(self):
        return (
            'monster_type_detail', (),
            {
                'slug': self.slug,
            }
        )

    def get_absolute_url_mobile(self):
        return self.get_absolute_url()


class MonsterSubtype(models.Model):
    name = models.CharField(
        max_length=32,
        db_index=True,
    )
    slug = models.SlugField(
        max_length=32,
        unique=True,
    )

    class Meta:
        ordering = ['name', ]

    def __str__(self):
        return self.name

    @models.permalink
    def get_absolute_url(self):
        return (
            'monster_subtype_detail', (),
            {
                'slug': self.slug,
            }
        )

    def get_absolute_url_mobile(self):
        return self.get_absolute_url()


class Monster(models.Model):
    rulebook = models.ForeignKey(
        Rulebook,
    )
    name = models.CharField(
        max_length=32,
        db_index=True,
    )
    slug = models.SlugField(
        max_length=32,
    )
    page = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
    )

    size = models.ForeignKey(
        RaceSize,
        null=True,
    )
    # noinspection PyShadowingBuiltins
    type = models.ForeignKey(
        MonsterType,
        help_text='Subtypes at the bottom of page',
    )
    subtypes = models.ManyToManyField(
        MonsterSubtype,
        blank=True,
    )

    hit_dice = models.CharField(
        max_length=32,
        help_text='Eg. "1d1+0 (1 hp)"',
    )
    initiative = models.SmallIntegerField(
    )
    armor_class = models.CharField(
        max_length=128,
        help_text='Only base AC, not Touch nor FlatFooted, eg. "32 (–1 size, +4 Dex, +19 natural)"',
    )
    touch_armor_class = models.SmallIntegerField(
        blank=True,
        null=True,
    )
    flat_footed_armor_class = models.SmallIntegerField(
        blank=True,
        null=True,
    )
    base_attack = models.SmallIntegerField(
    )
    grapple = models.SmallIntegerField(
    )
    attack = models.CharField(
        max_length=128,
        help_text='Eg. "+3 greatsword +23 melee (3d6+13/19–20) or slam +20 melee (2d8+10)"',
    )
    full_attack = models.CharField(
        max_length=128,
        help_text='Eg. "+3 greatsword +23/+18/+13 melee (3d6+13/19–20) or slam +20 melee (2d8+10)"',
    )
    space = models.PositiveSmallIntegerField(
        choices=SPACE_REACH_CHOICES,
    )
    reach = models.PositiveSmallIntegerField(
        choices=SPACE_REACH_CHOICES,
    )
    special_attacks = models.CharField(
        max_length=256,
        blank=True,
        help_text='Eg. "Spell-like abilities, spells"',
    )
    special_qualities = models.CharField(
        max_length=512,
        blank=True,
        help_text='Eg. "Damage reduction 10/evil, darkvision 60 ft., low-light vision, immunity to acid, cold, and '
                  'petrification, protective aura, regeneration 10, resistance to electricity 10 and fire 10, spell '
                  'resistance 30, tongues"',
    )
    fort_save = models.SmallIntegerField(
    )
    fort_save_extra = models.CharField(
        max_length=32,
        blank=True,
        help_text='Eg. "+18 against poison"',
    )
    reflex_save = models.SmallIntegerField(
    )
    reflex_save_extra = models.CharField(
        max_length=32,
        blank=True,
        help_text='Eg. "+18 against whatever"',
    )
    will_save = models.SmallIntegerField(
    )
    will_save_extra = models.CharField(
        max_length=32,
        blank=True,
        help_text='Eg. "+18 against illusions"',
    )

    # noinspection PyShadowingBuiltins
    str = models.SmallIntegerField(
    )
    dex = models.SmallIntegerField(
    )
    con = models.SmallIntegerField(
        blank=True,
        null=True,
        help_text='Leave blank for undeads',
    )
    # noinspection PyShadowingBuiltins
    int = models.SmallIntegerField(
    )
    wis = models.SmallIntegerField(
    )
    cha = models.SmallIntegerField(
    )
    environment = models.CharField(
        max_length=128,
        blank=True,
        help_text='Eg. "Any good-aligned plane"',
    )
    organization = models.CharField(
        max_length=128,
        blank=True,
        help_text='Eg. "Solitary or pair"',
    )
    challenge_rating = models.PositiveSmallIntegerField(
    )
    treasure = models.CharField(
        max_length=128,
        blank=True,
        help_text='Eg. "No coins; double goods; standard items"',
    )
    alignment = models.CharField(
        max_length=64,
        blank=True,
        help_text='Eg. "Always good (any)"',
    )
    advancement = models.CharField(
        max_length=64,
        blank=True,
        help_text='Eg. "15–21 HD (Large); 22–42 HD (Huge)"',
    )
    level_adjustment = models.SmallIntegerField(
        blank=True,
        null=True,
    )
    # TODO hit die, ECL;  ECL = LA + HD

    description = models.TextField(
        blank=True,
        help_text='Textile enabled!',
    )
    description_html = models.TextField(
        editable=False,
        blank=True,
    )

    combat = models.TextField(
        blank=True,
        help_text='Textile enabled!',
    )
    combat_html = models.TextField(
        editable=False,
        blank=True,
    )

    # noinspection PyMethodParameters,PyUnusedLocal
    def image_filename(instance, filename):
        return 'monster/%d.jpg' % instance.id

    image = models.ImageField(
        upload_to=image_filename,
        blank=True,
        null=True,
        help_text='auto-resized to 500px * 500px max, jpeg only plz.',
    )

    def save(self, *args, **kwargs):
        update_html_cache_attributes(self, 'description', 'combat')
        resize_image = bool(self.image and not self.image._committed)
        pending_image = self.image if self.image and not self.pk and not self.image._committed else None
        with transaction.atomic():
            if pending_image:
                self.image = None
            super(Monster, self).save(*args, **kwargs)
            if pending_image:
                self.image = pending_image
                super(Monster, self).save(update_fields=['image'])

            # resize
            if resize_image:
                filename = self.image.path
                with Image.open(filename) as image:
                    image.thumbnail((500, 500), Image.Resampling.LANCZOS)
                    image.save(filename)

    class Meta:
        unique_together = (("name", "rulebook",))
        ordering = ['name', ]

    def __str__(self):
        return self.name

    @models.permalink
    def get_absolute_url(self):
        return (
            'monster_detail', (),
            {
                'monster_slug': self.slug,
                'monster_id': self.id,
                'rulebook_slug': self.rulebook.slug,
                'rulebook_id': self.rulebook.id,
            }
        )

    @models.permalink
    def get_absolute_url_mobile(self):
        return (
            'monster_detail_mobile', (),
            {
                'monster_slug': self.slug,
                'monster_id': self.id,
                'rulebook_slug': self.rulebook.slug,
                'rulebook_id': self.rulebook.id,
            }
        )


class MonsterHasFeat(models.Model):
    monster = models.ForeignKey(
        Monster,
        related_name='feats',
    )
    feat = models.ForeignKey(
        Feat,
    )
    extra = models.CharField(
        blank=True,
        max_length=32
    )

    def __str__(self):
        return '%s → %s' % (self.monster, self.feat)


class MonsterHasSkill(models.Model):
    monster = models.ForeignKey(
        Monster,
        related_name='skills',
    )
    skill = models.ForeignKey(
        Skill,
    )
    ranks = models.PositiveSmallIntegerField(
    )

    extra = models.CharField(
        blank=True,
        max_length=32
    )

    def __str__(self):
        return '%s → %s (%s ranks)' % (self.monster, self.skill, self.ranks)


class MonsterSpeed(models.Model):
    race = models.ForeignKey(
        Monster,
    )
    # noinspection PyShadowingBuiltins
    type = models.ForeignKey(
        RaceSpeedType,
        related_name='+',
    )
    speed = models.PositiveSmallIntegerField()

    def __str__(self):
        return '%s — %s %s' % (self.race, self.type, self.speed)


class RaceType(models.Model):
    class BaseAttackType:
        FIGHTER = 'FIG'
        CLERIC = 'CLR'
        WIZARD = 'WIZ'

    BASE_ATTACK_TYPE_CHOICES = (
        (BaseAttackType.FIGHTER, u'Fighter'),
        (BaseAttackType.CLERIC, u'Cleric'),
        (BaseAttackType.WIZARD, u'Wizard'),
    )

    class BaseSaveType:
        GOOD = 'GOOD'
        BAD = 'BAD'

    BASE_SAVE_TYPE_CHOICES = (
        (BaseSaveType.GOOD, u'Good'),
        (BaseSaveType.BAD, u'Bad'),
    )

    name = models.CharField(
        max_length=32,
        db_index=True,
    )
    slug = models.SlugField(
        max_length=32,
        unique=True,
    )

    hit_die_size = models.PositiveSmallIntegerField(
    )
    base_attack_type = models.CharField(
        max_length=3,
        blank=False,
        null=False,
        choices=BASE_ATTACK_TYPE_CHOICES,
    )
    base_fort_save_type = models.CharField(
        max_length=4,
        blank=False,
        null=False,
        choices=BASE_SAVE_TYPE_CHOICES,
    )
    base_reflex_save_type = models.CharField(
        max_length=4,
        blank=False,
        null=False,
        choices=BASE_SAVE_TYPE_CHOICES,
    )
    base_will_save_type = models.CharField(
        max_length=4,
        blank=False,
        null=False,
        choices=BASE_SAVE_TYPE_CHOICES,
    )

    class Meta:
        ordering = ['name', ]

    def __str__(self):
        return self.name

    @models.permalink
    def get_absolute_url(self):
        return (
            'race_type_detail', (),
            {
                'race_type_slug': self.slug,
            }
        )

    @models.permalink
    def get_absolute_url_mobile(self):
        return (
            'race_type_detail_mobile', (),
            {
                'race_type_slug': self.slug,
            }
        )

    def baseAttack(self, level):
        if self.base_attack_type == RaceType.BaseAttackType.FIGHTER:
            return level
        if self.base_attack_type == RaceType.BaseAttackType.CLERIC:
            return int(level * 3 / 4.0)
        if self.base_attack_type == RaceType.BaseAttackType.WIZARD:
            return int(level / 2.0)

    def baseSave(self, level, saveType):
        if saveType == RaceType.BaseSaveType.GOOD:
            return 2 + int(level / 2.0)
        if saveType == RaceType.BaseSaveType.BAD:
            return int(level / 3.0)


class Race(models.Model):
    rulebook = models.ForeignKey(
        Rulebook,
    )
    name = models.CharField(
        max_length=32,
        db_index=True,
    )
    slug = models.SlugField(
        max_length=32,
    )
    page = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
    )

    size = models.ForeignKey(
        RaceSize,
    )
    # noinspection PyShadowingBuiltins
    str = models.SmallIntegerField(
        default=0,
    )
    dex = models.SmallIntegerField(
        default=0,
    )
    con = models.SmallIntegerField(
        default=0,
        blank=True,
        null=True,
        help_text='Leave blank for ---',
    )
    # noinspection PyShadowingBuiltins
    int = models.SmallIntegerField(
        default=0,
    )
    wis = models.SmallIntegerField(
        default=0,
    )
    cha = models.SmallIntegerField(
        default=0,
    )
    level_adjustment = models.SmallIntegerField(
        default=0,
    )
    space = models.PositiveSmallIntegerField(
        choices=SPACE_REACH_CHOICES,
    )
    reach = models.PositiveSmallIntegerField(
        choices=SPACE_REACH_CHOICES,
    )

    natural_armor = models.SmallIntegerField(
        blank=True,
        null=True,
        help_text='Only if there is any bonus! Omit for no bonus (do not write "0")',
    )

    automatic_languages = models.ManyToManyField(
        Language,
        blank=True,
        related_name='races_with_automatic',
    )
    bonus_languages = models.ManyToManyField(
        Language,
        blank=True,
        related_name='races_with_bonus',
    )

    race_type = models.ForeignKey(
        to=RaceType,
        blank=True,
        null=True,
        help_text='Pick from list. Hit Die, Attack bonus and Saves are calculated automatically.',
    )
    racial_hit_dice_count = models.PositiveSmallIntegerField(
        blank=True,
        null=True,
        help_text='Number of hit dice, for "6d8 Hit Dice" enter 6',
    )

    description = models.TextField(
        blank=True,
        help_text='Textile enabled! Do not enter Natural AC, Racial Feats, Racial HD nor Languages.',
    )
    description_html = models.TextField(
        editable=False,
        blank=True,
    )

    combat = models.TextField(
        blank=True,
        help_text='Textile enabled!',
    )
    combat_html = models.TextField(
        editable=False,
        blank=True,
    )

    racial_traits = models.TextField(
        blank=True,
        help_text='Textile enabled!',
    )
    racial_traits_html = models.TextField(
        editable=False,
        blank=True,
    )

    # noinspection PyMethodParameters,PyUnusedLocal
    def image_filename(instance, filename):
        return 'race/%d.jpg' % instance.id

    image = models.ImageField(
        upload_to=image_filename,
        blank=True,
        null=True,
        help_text='auto-resized to 500px * 500px max, jpeg only plz.',
    )

    def save(self, *args, **kwargs):
        update_html_cache_attributes(self, 'description', 'combat', 'racial_traits')
        resize_image = bool(self.image and not self.image._committed)
        pending_image = self.image if self.image and not self.pk and not self.image._committed else None
        with transaction.atomic():
            if pending_image:
                self.image = None
            super(Race, self).save(*args, **kwargs)
            if pending_image:
                self.image = pending_image
                super(Race, self).save(update_fields=['image'])

            # resize
            if resize_image:
                filename = self.image.path
                with Image.open(filename) as image:
                    image.thumbnail((500, 500), Image.Resampling.LANCZOS)
                    image.save(filename)

    class Meta:
        unique_together = (("name", "rulebook",))
        ordering = ['name', ]

    def __str__(self):
        return self.name

    @models.permalink
    def get_absolute_url(self):
        return (
            'race_detail', (),
            {
                'race_slug': self.slug,
                'race_id': self.id,
                'rulebook_slug': self.rulebook.slug,
                'rulebook_id': self.rulebook.id,
            }
        )

    @models.permalink
    def get_absolute_url_mobile(self):
        return (
            'race_detail_mobile', (),
            {
                'race_slug': self.slug,
                'race_id': self.id,
                'rulebook_slug': self.rulebook.slug,
                'rulebook_id': self.rulebook.id,
            }
        )

    def racialBaseAttack(self):
        if self.race_type:
            return self.race_type.baseAttack(self.racial_hit_dice_count)
        return None

    def racialBaseFortSave(self):
        if self.race_type:
            return self.race_type.baseSave(self.racial_hit_dice_count, self.race_type.base_fort_save_type)
        return None

    def racialBaseReflexSave(self):
        if self.race_type:
            return self.race_type.baseSave(self.racial_hit_dice_count, self.race_type.base_reflex_save_type)
        return None

    def racialBaseWillSave(self):
        if self.race_type:
            return self.race_type.baseSave(self.racial_hit_dice_count, self.race_type.base_will_save_type)
        return None


class RaceSpeed(models.Model):
    race = models.ForeignKey(
        Race,
    )
    # noinspection PyShadowingBuiltins
    type = models.ForeignKey(
        RaceSpeedType,
        related_name='+',
    )
    speed = models.PositiveSmallIntegerField()

    def __str__(self):
        return '%s — %s %s' % (self.race, self.type, self.speed)


class RaceFavoredCharacterClass(models.Model):
    race = models.ForeignKey(
        Race,
        related_name='favored_classes',
    )
    character_class = models.ForeignKey(
        CharacterClass,
    )
    extra = models.CharField(
        blank=True,
        max_length=32,
    )

    def __str__(self):
        return '%s → %s' % (self.race, self.character_class)


class ItemSlot(models.Model):
    name = models.CharField(
        max_length=64,
        db_index=True,
    )
    slug = models.SlugField(
        max_length=64,
        unique=True,
    )

    class Meta:
        ordering = ['name', ]

    def __str__(self):
        return self.name


class ItemProperty(models.Model):
    name = models.CharField(
        max_length=64,
        db_index=True,
    )
    slug = models.SlugField(
        max_length=64,
        unique=True,
    )

    class Meta:
        ordering = ['name', ]

    def __str__(self):
        return self.name


class ItemAuraType(models.Model):
    name = models.CharField(
        max_length=64,
        db_index=True,
    )
    slug = models.SlugField(
        max_length=64,
        unique=True,
    )

    class Meta:
        ordering = ['name', ]

    def __str__(self):
        return self.name


class ItemActivationType(models.Model):
    name = models.CharField(
        max_length=64,
        db_index=True,
    )
    slug = models.SlugField(
        max_length=64,
        unique=True,
    )

    class Meta:
        ordering = ['name', ]

    def __str__(self):
        return self.name


class Item(models.Model):
    class ItemType:
        MUNDANE = 'MUN'
        MAGIC = 'MAG'
        ENHANCEMENT = 'ENH'

    ITEM_TYPE = (
        (ItemType.MUNDANE, u'Mundane Item'),
        (ItemType.MAGIC, u'Magic Item'),
        (ItemType.ENHANCEMENT, u'Enhancement'),
    )

    # noinspection PyShadowingBuiltins
    type = models.CharField(
        max_length=3,
        blank=False,
        null=False,
        choices=ITEM_TYPE,
    )

    name = models.CharField(
        max_length=64,
        db_index=True,
    )
    slug = models.SlugField(
        max_length=64,
        unique=True,
    )

    rulebook = models.ForeignKey(
        Rulebook,
    )
    page = models.PositiveSmallIntegerField(
        blank=True,
        null=True,
    )

    price_gp = models.PositiveIntegerField(
        blank=True,
        null=True,
        help_text='Price in gold pieces.',
    )
    price_bonus = models.PositiveSmallIntegerField(
        blank=True,
        null=True,
        help_text='Price as +X bonus (eg. Vorpal is +5 bonus).',
    )
    item_level = models.PositiveSmallIntegerField(
        blank=True,
        null=True,
        help_text='Used in Magic Item Compendium, NOT CASTER LEVEL!',
    )
    body_slot = models.ForeignKey(
        ItemSlot,
        blank=True,
        null=True,
        help_text='Only Mundane and Magic Items.',
    )
    # noinspection PyShadowingBuiltins
    property = models.ForeignKey(
        ItemProperty,
        blank=True,
        null=True,
        help_text='Only Armor and Magic Enhancements.'
    )
    caster_level = models.PositiveSmallIntegerField(
        blank=True,
        null=True,
        help_text='Not for Mundane Items.',
    )
    aura = models.ForeignKey(
        ItemAuraType,
        blank=True,
        null=True,
        help_text='Not for Mundane Items.',
    )
    aura_dc = models.CharField(
        blank=True,
        help_text='Not for Mundane Items.',
        max_length=16,
    )
    aura_schools = models.ManyToManyField(
        SpellSchool,
        blank=True,
        help_text='Not for Mundane Items.',
    )
    activation = models.ForeignKey(
        ItemActivationType,
        blank=True,
        null=True,
        help_text='Leave blank for —. Not for Mundane Items.',
    )
    weight = models.FloatField(
        blank=True,
        null=True,
        help_text='Leave blank for —. Not for Armor and Magic Enhancements.',
    )

    visual_description = models.TextField(
        blank=True,
        help_text='Automatically in italics!',
    )
    description = models.TextField(
        blank=False,
        help_text='Textile enabled!',
    )
    description_html = models.TextField(
        editable=False,
        blank=False,
    )

    cost_to_create = models.CharField(
        max_length=128,
        blank=True,
        help_text='Fill ONLY if you don\'t want cost to be calculated! (50% gold, 1/25 xp, 1/1000 days for regular, '
                  '"varies" for +x items). Use dash (-) to surpress this field.',
    )

    required_extra = models.CharField(
        max_length=64,
        blank=True,
        help_text='Anything extra in Prerequisites field. No textile!',
    )

    synergy_prerequisite = models.ForeignKey(
        'Item',
        blank=True,
        null=True,
        help_text='Only Armor and Magic Enhancements.',
        limit_choices_to={'type': ItemType.ENHANCEMENT},
    )

    # TODO descriptors, extra req

    required_feats = models.ManyToManyField(
        Feat,
        blank=True,
        limit_choices_to={'feat_categories__slug': 'item-creation'},
    )
    required_spells = models.ManyToManyField(
        Spell,
        blank=True,
    )

    class Meta:
        ordering = ['name', ]

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        # TODO remove params based on "only for"
        update_html_cache_attributes(self, 'description')
        super(Item, self).save(*args, **kwargs)

    @models.permalink
    def get_absolute_url(self):
        return (
            'item_detail', (),
            {
                'item_slug': self.slug,
                'item_id': self.id,
                'rulebook_slug': self.rulebook.slug,
                'rulebook_id': self.rulebook.id,
            }
        )

    @models.permalink
    def get_absolute_url_mobile(self):
        return (
            'item_detail_mobile', (),
            {
                'item_slug': self.slug,
                'item_id': self.id,
                'rulebook_slug': self.rulebook.slug,
                'rulebook_id': self.rulebook.id,
            }
        )


class NewsEntry(models.Model):
    published = models.DateField(
        blank=False,
        null=False,
    )

    title = models.CharField(
        blank=False,
        null=False,
        max_length=64,
    )

    body = models.TextField(
        help_text='Textile enabled!',
    )

    body_html = models.TextField(
        editable=False,
    )

    enabled = models.BooleanField(
        blank=False,
        null=False,
        default=True,
    )

    class Meta:
        verbose_name_plural = "news entries"
        ordering = ['-published', ]

    def __str__(self):
        return "%s (%s)" % (self.title, self.published)

    def save(self, *args, **kwargs):
        update_html_cache_attributes(self, 'body')
        super(NewsEntry, self).save(*args, **kwargs)


class StaticPage(models.Model):
    name = models.CharField(
        blank=False,
        null=False,
        unique=True,
        max_length=32,
    )

    body = models.TextField(
        help_text='Textile enabled!',
    )

    body_html = models.TextField(
        editable=False,
    )

    def __str__(self):
        return "%s" % self.name

    def save(self, *args, **kwargs):
        update_html_cache_attributes(self, 'body')
        super(StaticPage, self).save(*args, **kwargs)


class Rule(models.Model):
    name = models.CharField(
        blank=False,
        max_length=64,
        db_index=True,
    )
    slug = models.SlugField(
        max_length=64,
        unique=True,
    )

    body = models.TextField(
        help_text='Textile enabled!',
    )
    body_html = models.TextField(
        editable=False,
    )
    rulebook = models.ForeignKey(
        Rulebook,
        blank=False,
        null=False,
    )
    page_from = models.PositiveSmallIntegerField(
        blank=True,
        null=True,
    )
    page_to = models.PositiveSmallIntegerField(
        blank=True,
        null=True,
    )

    def __str__(self):
        return "%s (%s)" % (self.name, self.rulebook.name)

    def save(self, *args, **kwargs):
        update_html_cache_attributes(self, 'body')
        super(Rule, self).save(*args, **kwargs)

    @models.permalink
    def get_absolute_url(self):
        return (
            'rule_detail', (),
            {
                'rule_slug': self.slug,
                'rule_id': self.id,
                'rulebook_slug': self.rulebook.slug,
                'rulebook_id': self.rulebook.id,
            }
        )

    @models.permalink
    def get_absolute_url_mobile(self):
        return (
            'rule_detail_mobile', (),
            {
                'rule_slug': self.slug,
                'rule_id': self.id,
                'rulebook_slug': self.rulebook.slug,
                'rulebook_id': self.rulebook.id,
            }
        )


class RuleCondition(models.Model):
    """Recovered conditions catalog, previously stored without a Django model."""

    name = models.CharField(max_length=64)
    description = models.TextField()

    class Meta:
        db_table = 'dnd_rules_conditions'
        ordering = ('name',)

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('rule_condition_detail', kwargs={'condition_id': self.pk})


class CreatureTemplate(models.Model):
    """A published D&D creature template, not a Django presentation template."""

    rulebook = models.ForeignKey(Rulebook, on_delete=models.PROTECT)
    page = models.PositiveSmallIntegerField(null=True, blank=True)
    name = models.CharField(max_length=128)
    slug = models.SlugField(max_length=128)
    kind = models.CharField(max_length=16, choices=(('inherited', 'Inherited'), ('acquired', 'Acquired')))
    applicable_creatures = models.TextField()
    challenge_rating_adjustment = models.CharField(max_length=64, blank=True)
    level_adjustment = models.CharField(max_length=64, blank=True)
    mechanical_changes = models.TextField()
    description = models.TextField(blank=True)
    mechanical_changes_html = models.TextField(editable=False, blank=True)
    description_html = models.TextField(editable=False, blank=True)

    class Meta:
        ordering = ('name',)
        constraints = [models.UniqueConstraint(fields=('name', 'rulebook'), name='unique_creature_template_book')]

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        update_html_cache_attributes(self, 'mechanical_changes', 'description')
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('creature_template_detail', kwargs={'template_id': self.pk, 'slug': self.slug})


class SupplementalEntry(models.Model):
    """Source-backed D&D 3.5 mechanics not represented by the recovered schema."""

    KINDS = (
        ('mysteries', _('Shadow casting mysteries')),
        ('invocations', _('Invocations')),
        ('psionics', _('Psionic powers')),
        ('auras', _('Auras')),
        ('maneuvers', _('Martial maneuvers')),
        ('monstrous-traits', _('Monstrous traits')),
    )
    kind = models.CharField(max_length=24, choices=KINDS)
    rulebook = models.ForeignKey(Rulebook, on_delete=models.PROTECT)
    page = models.PositiveSmallIntegerField(null=True, blank=True)
    name = models.CharField(max_length=128)
    slug = models.SlugField(max_length=128)
    category = models.CharField(max_length=128, blank=True,
                                help_text='School, discipline, path or other printed category.')
    level = models.CharField(max_length=64, blank=True)
    prerequisites = models.TextField(blank=True)
    mechanics = models.TextField()
    description = models.TextField(blank=True)
    mechanics_html = models.TextField(blank=True, editable=False)
    description_html = models.TextField(blank=True, editable=False)

    class Meta:
        ordering = ('name',)
        constraints = [models.UniqueConstraint(fields=('kind', 'rulebook', 'name'),
                                               name='unique_supplemental_entry_source')]

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        update_html_cache_attributes(self, 'mechanics', 'description', normalize_source=self.kind != 'psionics')
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('supplemental_detail', kwargs={'kind': self.kind,
                                                      'slug': self.slug, 'entry_id': self.pk})


class MysteryDetail(models.Model):
    entry = models.OneToOneField(SupplementalEntry, on_delete=models.CASCADE, related_name='mystery_detail')
    PATHS = (('apprentice', _('Apprentice')), ('initiate', _('Initiate')), ('master', _('Master')))
    path = models.CharField(max_length=32, blank=True)
    grade = models.CharField(max_length=16, choices=PATHS, blank=True)
    mystery_level = models.PositiveSmallIntegerField(null=True, blank=True)
    casting_time = models.CharField(max_length=100, blank=True)
    range = models.CharField(max_length=100, blank=True)
    duration = models.CharField(max_length=100, blank=True)
    saving_throw = models.CharField(max_length=100, blank=True)
    spell_resistance = models.CharField(max_length=100, blank=True)


class InvocationDetail(models.Model):
    entry = models.OneToOneField(SupplementalEntry, on_delete=models.CASCADE, related_name='invocation_detail')
    GRADES = (('least', _('Least')), ('lesser', _('Lesser')),
              ('greater', _('Greater')), ('dark', _('Dark')))
    TYPES = (('blast', _('Eldritch blast')), ('essence', _('Eldritch essence')),
             ('shape', _('Blast shape')), ('other', _('Other invocation')))
    grade = models.CharField(max_length=16, choices=GRADES, blank=True)
    invocation_type = models.CharField(max_length=16, choices=TYPES, blank=True)
    equivalent_level = models.PositiveSmallIntegerField(null=True, blank=True)
    character_class = models.ForeignKey(CharacterClass, on_delete=models.PROTECT, null=True, blank=True)
    activation = models.CharField(max_length=100, blank=True)
    range = models.CharField(max_length=100, blank=True)
    duration = models.CharField(max_length=100, blank=True)


class PsionicPowerDetail(models.Model):
    entry = models.OneToOneField(SupplementalEntry, on_delete=models.CASCADE, related_name='psionic_detail')
    DISCIPLINES = (
        ('Clairsentience', _('Clairsentience')),
        ('Metacreativity', _('Metacreativity')),
        ('Psychokinesis', _('Psychokinesis')),
        ('Psychometabolism', _('Psychometabolism')),
        ('Psychoportation', _('Psychoportation')),
        ('Telepathy', _('Telepathy')),
    )
    discipline = models.CharField(max_length=32, choices=DISCIPLINES, blank=True)
    power_points = models.PositiveSmallIntegerField(null=True, blank=True)
    manifestation_time = models.CharField(max_length=100, blank=True)
    range = models.CharField(max_length=100, blank=True)
    duration = models.CharField(max_length=100, blank=True)
    saving_throw = models.CharField(max_length=100, blank=True)
    power_resistance = models.CharField(max_length=100, blank=True)
    augment = models.TextField(blank=True)


class PsionicClassLevel(models.Model):
    SPECIALTIES = (
        ('Egoist', _('Egoist')),
        ('Kineticist', _('Kineticist')),
        ('Nomad', _('Nomad')),
        ('Seer', _('Seer')),
        ('Shaper', _('Shaper')),
        ('Telepath', _('Telepath')),
    )
    power = models.ForeignKey(PsionicPowerDetail, on_delete=models.CASCADE, related_name='class_levels')
    character_class = models.ForeignKey(CharacterClass, on_delete=models.PROTECT)
    level = models.PositiveSmallIntegerField()
    specialty = models.CharField(max_length=16, choices=SPECIALTIES, blank=True, default='')
    power_points = models.PositiveSmallIntegerField(null=True, blank=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=('power', 'character_class', 'specialty'),
                                               name='unique_psionic_class_access')]


class PsionicMantleLevel(models.Model):
    MANTLES = (
        ('Chaos', _('Chaos')),
        ('Communication', _('Communication')),
        ('Conflict', _('Conflict')),
        ('Consumption', _('Consumption')),
        ('Corruption and Madness', _('Corruption and Madness')),
        ('Creation', _('Creation')),
        ('Death', _('Death')),
        ('Deception', _('Deception')),
        ('Destruction', _('Destruction')),
        ('Elements', _('Elements')),
        ('Energy', _('Energy')),
        ('Evil', _('Evil')),
        ('Fate', _('Fate')),
        ('Force', _('Force')),
        ('Freedom', _('Freedom')),
        ('Good', pgettext_lazy('psionic mantle', 'Good')),
        ('Guardian', _('Guardian')),
        ('Justice', _('Justice')),
        ('Knowledge', _('Knowledge')),
        ('Law', _('Law')),
        ('Life', _('Life')),
        ('Light and Darkness', _('Light and Darkness')),
        ('Magic', _('Magic')),
        ('Mental Power', _('Mental Power')),
        ('Natural World', _('Natural World')),
        ('Pain and Suffering', _('Pain and Suffering')),
        ('Physical Power', _('Physical Power')),
        ('Repose', _('Repose')),
        ('The Planes', _('The Planes')),
        ('Time', _('Time')),
    )
    power = models.ForeignKey(PsionicPowerDetail, on_delete=models.CASCADE, related_name='mantle_levels')
    mantle = models.CharField(max_length=32, choices=MANTLES)
    level = models.PositiveSmallIntegerField()
    power_points = models.PositiveSmallIntegerField(null=True, blank=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=('power', 'mantle'),
                                               name='unique_psionic_mantle_access')]


class AuraDetail(models.Model):
    entry = models.OneToOneField(SupplementalEntry, on_delete=models.CASCADE, related_name='aura_detail')
    character_class = models.ForeignKey(CharacterClass, on_delete=models.PROTECT, null=True, blank=True)
    monster = models.ForeignKey(Monster, on_delete=models.PROTECT, null=True, blank=True)
    radius = models.CharField(max_length=100, blank=True)
    activation = models.CharField(max_length=100, blank=True)
    targets = models.CharField(max_length=200, blank=True)
    duration = models.CharField(max_length=100, blank=True)


class ManeuverDetail(models.Model):
    entry = models.OneToOneField(SupplementalEntry, on_delete=models.CASCADE, related_name='maneuver_detail')
    DISCIPLINES = tuple((name, name) for name in (
        'Desert Wind', 'Devoted Spirit', 'Diamond Mind', 'Iron Heart',
        'Setting Sun', 'Shadow Hand', 'Stone Dragon', 'Tiger Claw', 'White Raven'))
    TYPES = (('strike', _('Strike')), ('boost', _('Boost')),
             ('counter', _('Counter')), ('stance', _('Stance')))
    discipline = models.CharField(max_length=32, choices=DISCIPLINES, blank=True)
    maneuver_level = models.PositiveSmallIntegerField(null=True, blank=True)
    maneuver_type = models.CharField(max_length=16, choices=TYPES, blank=True)
    initiation_action = models.CharField(max_length=100, blank=True)
    range = models.CharField(max_length=100, blank=True)
    target = models.CharField(max_length=200, blank=True)
    duration = models.CharField(max_length=100, blank=True)


class MonstrousTraitDetail(models.Model):
    entry = models.OneToOneField(SupplementalEntry, on_delete=models.CASCADE, related_name='trait_detail')
    TYPES = (('Ex', _('Extraordinary')), ('Su', _('Supernatural')), ('Sp', _('Spell-like')))
    ROLES = (('attack', _('Special attack')), ('quality', _('Special quality')))
    ability_type = models.CharField(max_length=2, choices=TYPES, blank=True)
    role = models.CharField(max_length=8, choices=ROLES, blank=True)
    monsters = models.ManyToManyField(Monster, blank=True, related_name='supplemental_traits')
    activation = models.CharField(max_length=100, blank=True)
    uses = models.CharField(max_length=100, blank=True)
    save_dc = models.CharField(max_length=100, blank=True)


class EditorialGrant(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='editorial_grants')
    resource = models.CharField(max_length=64)
    can_create = models.BooleanField(default=False)
    can_correct = models.BooleanField(default=False)
    can_translate = models.BooleanField(default=False)
    can_delete = models.BooleanField(default=False)
    can_import = models.BooleanField(default=False, verbose_name=_('Can publish imports directly'))

    class Meta:
        constraints = [models.UniqueConstraint(fields=('user', 'resource'), name='unique_editorial_grant')]

    def __str__(self):
        return '%s: %s' % (self.user.username, self.resource)


class EditorialProposal(models.Model):
    ACTIONS = (('create', 'Create'), ('correct', 'Correct'), ('translate', 'Translate'),
               ('delete', 'Remove'), ('item_reqs', 'Structure prerequisites'))
    STATES = (('pending', 'Pending'), ('approved', 'Approved'), ('rejected', 'Rejected'))

    resource = models.CharField(max_length=64)
    action = models.CharField(max_length=16, choices=ACTIONS)
    target_pk = models.PositiveIntegerField(null=True, blank=True)
    locale = models.CharField(max_length=8, blank=True)
    payload = models.JSONField()
    source_reference = models.TextField()
    source_digest = models.CharField(max_length=64, blank=True)
    status = models.CharField(max_length=16, choices=STATES, default='pending')
    author = models.ForeignKey(User, on_delete=models.PROTECT, related_name='editorial_proposals')
    reviewer = models.ForeignKey(User, on_delete=models.PROTECT, null=True, blank=True,
                                 related_name='reviewed_editorial_proposals')
    review_note = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ('-created_at',)

    @property
    def action_label(self):
        return {
            'create': _('Create'), 'correct': _('Correct'),
            'translate': _('Translate'), 'delete': _('Remove'),
            'item_reqs': _('Structure prerequisites'),
        }.get(self.action, self.action)

    @property
    def status_label(self):
        return {
            'pending': _('Pending'), 'approved': _('Approved'),
            'rejected': _('Rejected'),
        }.get(self.status, self.status)

    def __str__(self):
        return '%s %s #%s' % (self.get_action_display(), self.resource, self.pk)


class ItemCreationRequirements(models.Model):
    """The reviewed presentation, tied to the original item data it describes."""

    item = models.OneToOneField(Item, on_delete=models.CASCADE, related_name='creation_requirements')
    requirements = models.JSONField()
    source = models.JSONField()
    source_digest = models.CharField(max_length=64)
    proposal = models.ForeignKey(EditorialProposal, on_delete=models.PROTECT)


class PublishedTranslation(models.Model):
    resource = models.CharField(max_length=64)
    target_pk = models.PositiveIntegerField()
    locale = models.CharField(max_length=8, default='pt-br')
    payload = models.JSONField()
    source_digest = models.CharField(max_length=64)
    author = models.ForeignKey(User, on_delete=models.PROTECT, related_name='authored_translations')
    reviewer = models.ForeignKey(User, on_delete=models.PROTECT, related_name='approved_translations')
    approved_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=('resource', 'target_pk', 'locale'),
                                               name='unique_published_translation')]


class CatalogImportBatch(models.Model):
    class State(models.TextChoices):
        QUEUED = 'queued', _('Waiting for validation')
        VALIDATING = 'validating', _('Validating')
        READY = 'ready', _('Ready to review')
        APPROVED = 'approved', _('Waiting to publish')
        PUBLISHING = 'publishing', _('Publishing')
        PUBLISHED = 'published', _('Published')
        FAILED = 'failed', _('Failed')
        EXPIRED = 'expired', _('Expired')
        CANCELLED = 'cancelled', _('Cancelled')

    author = models.ForeignKey(User, on_delete=models.CASCADE)
    resource = models.CharField(max_length=64)
    kind = models.CharField(max_length=32, blank=True)
    state = models.CharField(max_length=16, choices=State.choices, default=State.QUEUED, db_index=True)
    language = models.CharField(max_length=5, default='en-us')
    json_file = models.BooleanField(default=False)
    payload = models.TextField()
    preview = models.JSONField(default=list)
    digest = models.CharField(max_length=64, blank=True)
    count = models.PositiveIntegerField(default=0)
    processed = models.PositiveIntegerField(default=0)
    error = models.TextField(blank=True)
    notify_pending = models.BooleanField(default=False)
    notify_failed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


class CollaboratorInvite(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='editorial_invite')
    token_hash = models.CharField(max_length=64, blank=True)
    expires_at = models.DateTimeField()
    activated_at = models.DateTimeField(null=True, blank=True)
    access_state = models.CharField(max_length=16, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def access_state_label(self):
        return {
            'pending': _('Pending'), 'active': _('Active'), 'revoked': _('Revoked'),
        }.get(self.access_state, self.access_state)
