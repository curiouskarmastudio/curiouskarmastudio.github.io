/* Curious Karma Studio: tiny dependency-free analytics + video facade. */
(function () {
  'use strict';
  window.dataLayer = window.dataLayer || [];

  document.addEventListener('click', function (event) {
    var target = event.target;
    if (!target || !target.closest) { return; }

    var sub = target.closest('[data-subscribe]');
    if (sub) {
      var where = sub.getAttribute('data-location') || 'unknown';
      window.dataLayer.push({ event: 'subscribe_click', location: where });
      if (window.gtag) { window.gtag('event', 'subscribe_click', { location: where }); }
      return;
    }

    var facade = target.closest('[data-video-id]');
    if (facade) {
      var id = facade.getAttribute('data-video-id');
      var iframe = document.createElement('iframe');
      iframe.src = 'https://www.youtube-nocookie.com/embed/' + encodeURIComponent(id) + '?autoplay=1';
      iframe.title = facade.getAttribute('data-video-title') || 'YouTube video player';
      iframe.allow = 'accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share';
      iframe.setAttribute('allowfullscreen', '');
      iframe.setAttribute('referrerpolicy', 'strict-origin-when-cross-origin');
      var holder = facade.parentNode;
      holder.replaceChild(iframe, facade);
      iframe.focus();
      window.dataLayer.push({ event: 'video_play', video_id: id });
      if (window.gtag) { window.gtag('event', 'video_play', { video_id: id }); }
    }
  });
})();
