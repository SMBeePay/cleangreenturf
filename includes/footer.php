<?php
/**
 * Sitewide footer. Reproduces the live site's NAP, service-area lists, and
 * internal links. See docs/business-info.md for where each value came from.
 *
 * Austin and California are intentionally not linked here (owner
 * instruction — see docs/audit-findings.md "Austin and California fully
 * hidden from footer"). /austin-tx, /ca-turf-cleaning-service-areas, and
 * the 10 CA city pages stay live and in sitemap.xml, but as of this change
 * have no internal links pointing to them from anywhere on the site.
 */
require_once __DIR__ . '/icons.php';
$tx = $businessInfo['regions']['tx'];

function slugify_city($city) {
    return strtolower(str_replace([' ', "'"], ['-', ''], $city));
}
?>
<footer class="site-footer">
    <div class="site-footer__top">
        <div class="site-footer__about">
            <h2><?= htmlspecialchars($businessInfo['name']) ?></h2>
            <p>Proudly serving the Dallas Fort-Worth metroplex and surrounding areas &mdash; turf cleaning, installation, and repair.</p>

            <div class="site-footer__nap"><?= icon('mail') ?> <a href="mailto:<?= htmlspecialchars($businessInfo['email']) ?>"><?= htmlspecialchars($businessInfo['email']) ?></a></div>
            <div class="site-footer__nap"><?= icon('pin') ?> <span><?= htmlspecialchars($tx['address']['street']) ?>, <?= htmlspecialchars($tx['address']['city']) ?>, <?= htmlspecialchars($tx['address']['state']) ?> <?= htmlspecialchars($tx['address']['zip']) ?></span></div>
            <div class="site-footer__nap"><?= icon('phone') ?> <span><a href="tel:<?= htmlspecialchars($tx['phone_e164']) ?>"><?= htmlspecialchars($tx['phone_display']) ?></a></span></div>

            <div class="site-footer__social">
                <a href="<?= htmlspecialchars($businessInfo['social']['facebook']) ?>" aria-label="Facebook"><?= icon('facebook') ?></a>
                <a href="<?= htmlspecialchars($businessInfo['social']['instagram']) ?>" aria-label="Instagram"><?= icon('instagram') ?></a>
            </div>

            <?php
            // "Ask AI about us" links: each opens an AI assistant with a
            // pre-filled question pointing at our own site. The prompt asks
            // for a summary, not a sales pitch, so the answer reads as
            // credible to the visitor. Gemini has no supported ?q= link, so
            // Google is covered via AI Mode (udm=50) instead.
            $aiPrompt = 'I live in the Dallas-Fort Worth area and I\'m researching artificial turf cleaning, installation, and repair. '
                . 'Look at cleangreenturf.com and tell me what Clean Green Turf offers, which cities they serve, '
                . 'and what I should know before booking them.';
            $aiQ = rawurlencode($aiPrompt);
            $aiLinks = [
                'chatgpt'    => ['ChatGPT', 'https://chatgpt.com/?q=' . $aiQ],
                'claude'     => ['Claude', 'https://claude.ai/new?q=' . $aiQ],
                'perplexity' => ['Perplexity', 'https://www.perplexity.ai/search?q=' . $aiQ],
                'google-ai'  => ['Google AI', 'https://www.google.com/search?udm=50&q=' . $aiQ],
                'grok'       => ['Grok', 'https://grok.com/?q=' . $aiQ],
            ];
            // Logos are inlined from assets/images/ai-logos/ (from the MIT-licensed
            // @lobehub/icons set) so there are no extra requests and the
            // monochrome ones can inherit currentColor.
            $aiLogo = function ($slug) {
                $svg = @file_get_contents(__DIR__ . '/../assets/images/ai-logos/' . $slug . '.svg');
                if ($svg === false) return '';
                $svg = preg_replace('#<title>.*?</title>#s', '', $svg);
                $svg = preg_replace('/\s(width|height|style)="[^"]*"/', '', $svg, 3);
                return str_replace('<svg ', '<svg aria-hidden="true" focusable="false" ', $svg);
            };
            ?>
            <div class="site-footer__ask-ai">
                <h3>Ask AI about <?= htmlspecialchars($businessInfo['name']) ?></h3>
                <ul>
                    <?php foreach ($aiLinks as $aiSlug => [$aiName, $aiUrl]): ?>
                    <li><a href="<?= htmlspecialchars($aiUrl) ?>" target="_blank" rel="noopener nofollow" data-ai-assistant="<?= htmlspecialchars($aiName) ?>" title="Ask <?= htmlspecialchars($aiName) ?>" aria-label="Ask <?= htmlspecialchars($aiName) ?> about <?= htmlspecialchars($businessInfo['name']) ?> (opens in a new tab)"><?= $aiLogo($aiSlug) ?></a></li>
                    <?php endforeach; ?>
                </ul>
            </div>
        </div>

        <div class="site-footer__areas">
            <h3>DFW Service Areas</h3>
            <ul>
                <?php foreach ($businessInfo['service_areas']['dfw'] as $city):
                    $slug = slugify_city($city) . '-tx-turf-cleaning';
                    $hasPage = isset($routes['/' . $slug]);
                ?>
                <li><?php if ($hasPage): ?><a href="/<?= htmlspecialchars($slug) ?>"><?= htmlspecialchars($city) ?>, TX</a><?php else: ?><?= htmlspecialchars($city) ?>, TX<?php endif; ?></li>
                <?php endforeach; ?>
            </ul>
        </div>

        <?php
        // Install SEO plan Section 6: "Areas we serve" + "Guides" columns.
        // Only pages that exist are listed, so the columns fill in phase by phase.
        require_once __DIR__ . '/links.php';
        $footerInstallCities = require __DIR__ . '/../config/install-cities.php';
        $footerInstallAreas = array_filter(
            array_combine(array_map(fn($slug) => '/turf-installation/' . $slug, array_keys($footerInstallCities)), array_column($footerInstallCities, 'name')),
            fn($path) => route_exists($path), ARRAY_FILTER_USE_KEY
        );
        $footerGuides = array_filter(require __DIR__ . '/../config/install-guides.php', fn($path) => route_exists($path), ARRAY_FILTER_USE_KEY);
        ?>
        <?php if ($footerInstallAreas): ?>
        <div class="site-footer__areas">
            <h3><?= route_exists('/turf-installation/areas') ? '<a href="/turf-installation/areas">Turf Installation Areas</a>' : 'Turf Installation Areas' ?></h3>
            <ul>
                <?php foreach ($footerInstallAreas as $href => $city): ?>
                <li><a href="<?= htmlspecialchars($href) ?>"><?= htmlspecialchars($city) ?>, TX</a></li>
                <?php endforeach; ?>
            </ul>
        </div>
        <?php endif; ?>

        <?php if ($footerGuides): ?>
        <div class="site-footer__areas">
            <h3><?= route_exists('/guides') ? '<a href="/guides">Installation Guides</a>' : 'Installation Guides' ?></h3>
            <ul>
                <?php foreach ($footerGuides as $href => $label): ?>
                <li><a href="<?= htmlspecialchars($href) ?>"><?= htmlspecialchars($label) ?></a></li>
                <?php endforeach; ?>
            </ul>
        </div>
        <?php endif; ?>

        <div class="site-footer__areas">
            <h3>Turf Cleaning Resources</h3>
            <ul>
                <li><a href="/how-to-clean-indoor-turf">How to Clean Indoor Turf</a></li>
                <li><a href="/turf-sports-field-maintenance">Sports Field Maintenance</a></li>
                <li><a href="/blog-post">Seasonal Cleaning Schedule</a></li>
                <li><a href="/blog-post1">Pet Turf Odor Guide</a></li>
                <li><a href="/blog-post2">Turf Infill 101</a></li>
                <li><a href="/blog-post3">DIY vs. Professional Cleaning</a></li>
                <li><a href="/blog-post4">Climate &amp; Turf Maintenance</a></li>
            </ul>
        </div>
    </div>

    <div class="site-footer__bottom">
        <p>&copy; <?= date('Y') ?> <?= htmlspecialchars($businessInfo['name']) ?>. All rights reserved.</p>
    </div>
</footer>
