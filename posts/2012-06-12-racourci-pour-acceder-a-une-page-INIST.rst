.. title: racourci pour accéder à une page INIST
.. slug: 2012-06-12-racourci-pour-acceder-a-une-page-INIST
.. date: 2012-06-12 13:36:57
.. type: text
.. tags: code, code/shell, shell, open-science


- dans un journal qui nécessite un abonnement pour accéder au contenu,
  il faut passer par le serveur de l'INIST.


.. TEASER_END
.. warning::

  This post is certainly obsolete...



-  pour ne pas avoir à taper ".gate1.inist.fr" pour accéder au texte
   d'un papier, on peut utiliser un bookmarklet avec comme adresse:

   ::

       javascript:window.location=window.location.protocol+'//'+window.location.hostname+".gate1.inist.fr"+window.location.pathname;

-  maintenant, sur la page incriminée, cliquer sur ce bookmark, et
   voilà.

- pour en savoir plus sur les bookmarklets, suivre https://support.mozilla.org/en-US/kb/bookmarklets-perform-common-web-page-tasks .
