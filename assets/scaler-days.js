/* SRIDHA CLASSES — UKSSSC Scaler: क्लास नोट्स व अभ्यास सेट का डेटा (यहीं नया दिन जोड़ें) */
    /* ---------------------------------------------------------------
       क्लास नोट्स और अभ्यास सेट की सूची

       नया दिन जोड़ने के लिए नीचे दी गई आख़िरी लाइन कॉपी करें,
       उससे पहले comma (,) लगाएँ और सिर्फ़ तारीख़ व टॉपिक बदल दें।
       date में साल-महीना-दिन लिखें, जैसे '2026-12-10'।
       लिंक तैयार होने तक '#' रखें — तब 'जल्द जोड़ा जाएगा' दिखेगा।
       --------------------------------------------------------------- */
    const SCALER_DAYS = [
      {
        date: '2026-12-09',
        title: 'शुरुआती क्लास — पाठ्यक्रम व योजना',
        topics: 'पाठ्यक्रम की पूरी रूपरेखा, विषयों का भार, दैनिक अध्ययन योजना और नोट्स बनाने का तरीका।',
        notes: '#',
        practice: '#',
        test: '#'
      }
    ];

    (function () {
      var MONTHS = ['जनवरी', 'फ़रवरी', 'मार्च', 'अप्रैल', 'मई', 'जून', 'जुलाई', 'अगस्त', 'सितंबर', 'अक्टूबर', 'नवंबर', 'दिसंबर'];

      function hindiDigits(value) {
        var map = { '0': '०', '1': '१', '2': '२', '3': '३', '4': '४', '5': '५', '6': '६', '7': '७', '8': '८', '9': '९' };
        return String(value).replace(/[0-9]/g, function (d) { return map[d]; });
      }

      function formatDate(iso) {
        var parts = String(iso || '').split('-');
        if (parts.length !== 3) { return String(iso || ''); }
        var day = parseInt(parts[2], 10);
        var month = parseInt(parts[1], 10);
        if (!day || !month || month < 1 || month > 12) { return String(iso); }
        return hindiDigits(day < 10 ? '0' + day : day) + ' ' + MONTHS[month - 1] + ' ' + hindiDigits(parts[0]);
      }

      function hasLink(value) {
        return typeof value === 'string' && value !== '' && value !== '#';
      }

      function makeLink(label, href) {
        var a = document.createElement('a');
        a.className = 'day-link';
        a.href = href;
        a.textContent = label;
        return a;
      }

      function makePending(label) {
        var span = document.createElement('span');
        span.className = 'day-pending';
        span.textContent = label + ': जल्द जोड़ा जाएगा';
        return span;
      }

      function buildCard(day, mode) {
        var card = document.createElement('article');
        card.className = 'day-card';

        var head = document.createElement('div');
        head.className = 'day-card-head';

        var date = document.createElement('span');
        date.className = 'day-date';
        date.textContent = formatDate(day.date);
        head.appendChild(date);

        var badge = document.createElement('span');
        badge.className = 'tag';
        badge.textContent = mode === 'practice' ? '25 प्रश्न' : 'नोट्स';
        head.appendChild(badge);

        card.appendChild(head);

        var title = document.createElement('h3');
        title.textContent = day.title || 'टॉपिक जल्द जोड़ा जाएगा';
        card.appendChild(title);

        if (day.topics) {
          var topics = document.createElement('p');
          topics.className = 'day-topics';
          topics.textContent = day.topics;
          card.appendChild(topics);
        }

        var actions = document.createElement('div');
        actions.className = 'day-actions';

        if (mode === 'practice') {
          if (hasLink(day.practice)) {
            actions.appendChild(makeLink('अभ्यास सेट खोलें', day.practice));
          } else {
            actions.appendChild(makePending('अभ्यास सेट'));
          }
          if (hasLink(day.test)) {
            actions.appendChild(makeLink('टेस्ट दें', day.test));
          }
        } else {
          if (hasLink(day.notes)) {
            actions.appendChild(makeLink('नोट्स पढ़ें', day.notes));
          } else {
            actions.appendChild(makePending('नोट्स'));
          }
          if (hasLink(day.practice)) {
            actions.appendChild(makeLink('अभ्यास सेट', day.practice));
          }
        }

        card.appendChild(actions);
        return card;
      }

      function renderList(targetId, mode) {
        var list = document.getElementById(targetId);
        if (!list) { return; }
        while (list.firstChild) { list.removeChild(list.firstChild); }

        if (!Array.isArray(SCALER_DAYS) || SCALER_DAYS.length === 0) {
          var empty = document.createElement('p');
          empty.className = 'note';
          empty.textContent = 'नए दिन जल्द जोड़े जाएँगे।';
          list.appendChild(empty);
          return;
        }

        for (var i = 0; i < SCALER_DAYS.length; i++) {
          list.appendChild(buildCard(SCALER_DAYS[i], mode));
        }
      }

      renderList('scaler-notes-list', 'notes');
      renderList('scaler-practice-list', 'practice');
    })();
