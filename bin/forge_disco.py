"""Forge: o uso do disco e o limiar único da cópia de trabalho (MP6, v0474 E3.251).

Acima de LIMIAR_DISCO por cento de uso, o `forge-copia` recusa cópia nova e manda limpar; o `forge-placar` mostra a medida.
`tamanho_da_copia` mede o que uma cópia ocupa (COPIA-LEVE-DISCO, v049 E1.2266); a meta (DECISÃO DO DONO D0 de 14/12,
E1.2274) compara isso com a árvore de trabalho: `cabe_na_meta` aceita até a árvore mais FOLGA_COPIA_MB. Ainda sem chamador.
Os números moram só aqui. Só biblioteca padrão.
"""
import os
import shutil
import stat

LIMIAR_DISCO = 90  # por cento de uso; acima dele, cópia nova é recusada
FOLGA_COPIA_MB = 10  # D0 de 14/12: a cópia nova custa a árvore de trabalho mais até 10 MB (MiB)


def pasta_existente(caminho):
    """O caminho ou o primeiro pai dele que existe (o destino da cópia ainda não existe)."""
    p = os.path.abspath(caminho)
    while not os.path.exists(p) and os.path.dirname(p) != p:
        p = os.path.dirname(p)
    return p


def uso_do_disco(caminho):
    """Porcentagem inteira de uso do disco que guarda o caminho, como o `df` (usado sobre usado mais livre), arredondada para cima."""
    u = shutil.disk_usage(pasta_existente(caminho))
    ocupavel = u.used + u.free
    return 100 if ocupavel <= 0 else -(-u.used * 100 // ocupavel)


def tamanho_da_copia(caminho):
    """Bytes que a cópia ocupa de fato: blocos alocados, como o `du`. Atalho conta só o próprio inode (não é seguido),
    cada inode conta uma vez (hardlink, laço de montagem) e a varredura não sai da pasta, então os objetos emprestados
    por `objects/info/alternates` ficam fora. Entrada apagada durante a varredura fica fora; qualquer outro erro
    (caminho ausente, arquivo no lugar da pasta, permissão negada) sobe como OSError com o caminho, nunca vira 0.
    Mede o que a cópia ocupa; a meta compara isso com a árvore de trabalho (`cabe_na_meta`), sem teto fixo."""
    raiz = os.fspath(caminho)
    topo = os.stat(raiz)
    vistos, total, pendentes = {(topo.st_dev, topo.st_ino)}, topo.st_blocks * 512, [raiz]
    while pendentes:
        pasta = pendentes.pop()
        try:
            entradas = list(os.scandir(pasta))
        except FileNotFoundError:
            if pasta == raiz:
                raise
            continue  # pasta apagada depois de vista
        for entrada in entradas:
            try:
                st = entrada.stat(follow_symlinks=False)
            except FileNotFoundError:
                continue  # apagada depois de listada
            chave = (st.st_dev, st.st_ino)
            if chave in vistos:
                continue
            vistos.add(chave)
            total += st.st_blocks * 512
            if stat.S_ISDIR(st.st_mode):
                pendentes.append(entrada.path)
    return total


def cabe_na_meta(ocupado, arvore):
    """Meta da D0 de 14/12: a cópia (bytes que ela ocupa) cabe na árvore de trabalho (bytes) mais FOLGA_COPIA_MB.
    A D0 mede `ocupado` pelo delta do `df`; `tamanho_da_copia` conta o clone de blocos pelo tamanho cheio, como o `du`."""
    return ocupado <= arvore + FOLGA_COPIA_MB * 1024 * 1024
