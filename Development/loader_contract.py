"""Ordered TOC/XML graph using the original WotLK loader path contract.

Do not silently accept POSIX separators: the native client's FrameXML log
reports those mixed paths as load failures, even when the OS can open them.
"""
import posixpath
import xml.etree.ElementTree as ET


def loader_order(files, roots):
    spelling = {name.casefold(): name for name in files}
    assert len(spelling) == len(files), 'Case-colliding loader paths'
    active, order = set(), []

    def visit(name):
        actual = spelling.get(name.casefold())
        assert actual, 'Missing loader reference: ' + name
        assert actual not in active, 'Circular loader include: ' + actual
        order.append(actual)
        if not actual.endswith(('.xml', '.toc')):
            return
        active.add(actual)
        if actual.endswith('.toc'):
            refs = [line.strip() for line in files[actual].decode('utf-8-sig').splitlines()
                    if line.strip() and not line.lstrip().startswith('#')]
        else:
            refs = [e.get('file') for e in ET.fromstring(files[actual]).iter()
                    if e.tag.rsplit('}', 1)[-1] in ['Script', 'Include'] and e.get('file')]
        for ref in refs:
            assert '/' not in ref, 'WotLK loader requires backslashes: ' + actual + ' -> ' + ref
            child = posixpath.normpath(posixpath.dirname(actual) + '/' + ref.replace('\\', '/'))
            assert child.split('/')[0] in roots, 'Loader reference outside package: ' + child
            visit(child)
        active.remove(actual)

    for root in roots:
        visit(root + '/' + root + '.toc')
    return order
