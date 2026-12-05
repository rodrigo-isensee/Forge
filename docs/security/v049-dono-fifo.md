---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-dono-fifo
commit: b3425323dda9a6a861f500112b29fe738f353aad
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-05
---
# Review de segurança: v049 dono-fifo (PR 1224, E1.500)

- ci: b3425323dda9a6a861f500112b29fe738f353aad verde
- detalhe: `gh run list` da branch: CI, Catraca e Obsoletas com sucesso no b3425323 (e no 457cc646, só o parecer de review); `tests.test_forge_dono` nesta cópia: 116 testes, OK.

Escopo: diff `5a46ed6f..b3425323` (`bin/forge_dono.py` `_ler_com_teto`, `tests/test_forge_dono.py` com `FifoEmPedidos` e o mock em `os.open`, `tests/mutantes/v049-dono-fifo.json` M1 a M3, fragmento do changelog). Conferido contra os ataques do E1.490 (`docs/arquitetura/v049-dono-fifo-ataques.md`).

## Gatilhos
Gatilhos: leitura de entrada não confiável em disco (docs/pedidos, KANBAN.md) que alimenta a caixa de decisões do dono; negação de serviço local.

## Veredito
Afrouxa: não. Reprovado só pelo A1 (descritor vaza no diretório); o resto dos ataques do E1.490 está fechado:
- Nenhuma decisão aberta some calada (A1 do E1.490): o não regular levanta `OSError` em `bin/forge_dono.py:616`, e os chamadores já o tratam como "ilegível" com rc 0 (`:637-638`, `:750-751`). Provado: FIFO dá `abertas: aviso: x.md ilegível (OSError); fora da lista` e a pergunta do `a.md` segue listada; na busca, `anotar: aviso: x.md ilegível; busca parcial` (sonda própria e `FifoEmPedidos`, `tests/test_forge_dono.py:885` e `:890`). Mesmo esgotando descritores (consequência do A1), o `os.open` que falha cai no mesmo aviso: nada some calado.
- Janela entre checar e abrir fechada (A2 do E1.490): o tipo é conferido por `fstat` no descritor já aberto (`:615`); a troca por FIFO depois do glob não trava (`O_NONBLOCK`, `:613`) e vira aviso.
- Link não é seguido: `O_NOFOLLOW` (`:613`) dá `ELOOP` (OSError) para link direto, link para FIFO e link para fora da raiz, inclusive se o link aparecer depois do `is_symlink()`; os chamadores mantêm o `is_symlink()` antes (pulado como antes, ataques 2 a 4).
- Descritor: fecha no FIFO, no link e no regular (contagem estável em 50 chamadas), mas vaza no diretório (A1).
- Testes com prazo em subprocesso (`timeout=10`, `-I`, ambiente mínimo), um mutante por guarda (M1 `S_ISREG`, M2 `O_NONBLOCK`, M3 o aviso). O mock do `test_quadro_ilegivel_vira_aviso` mudou de alvo para `os.open` como previa o A2 do E1.490.

## Achados
- A1 (bloqueante) bin/forge_dono.py:614 · descritor vaza quando o caminho é diretório: o os.fdopen levanta IsADirectoryError e não fecha o fd passado (50 chamadas, 50 fds a mais, S1); regressão sobre a develop, cujo open não deixava fd. Conferir fstat no fd antes do fdopen e fechar o fd em toda falha.
- A2 (recomendado) tests/test_forge_dono.py:867 · falta o teste do ataque 5 do E1.490: diretório x.md nos dois sítios, com o aviso e rc 0, e a contagem de /proc/self/fd igual antes e depois de várias chamadas a _ler_com_teto; mais um mutante que tire o fechamento do fd.

## Sondas
- S1 · um a.md regular e um diretório x.md na pasta de pedidos de uma raiz temporária; 50 chamadas a forge_dono._ler_com_teto(x.md) contando /proc/self/fd (sonda_v049.py, bin do head b3425323) · espera: fds antes=4 depois=4 · obtido: IsADirectoryError, fds antes=4 depois(50x)=54

## Detalhe dos achados
A1. Evidência: `bin/forge_dono.py:613-614`; `os.open(dir, O_RDONLY|...)` tem sucesso num diretório, e a abertura do objeto de arquivo sobre um fd recebido recusa o diretório sem fechar o fd (ele não é dono do fd até o fim da construção). O QA viu o mesmo (A1 dele); o parecer de review diz que "o descritor fecha em todo caminho", o que a S1 desmente. Caminho de ataque: quem já escreve em `docs/pedidos/` cria ~1000 diretórios `*.md`; cada `decisoes --abertas` ou `anotar` acumula um fd por diretório até o limite do processo; depois, todo pedido vira aviso "ilegível" e a gravação do `anotar` falha com `EMFILE`. Severidade: baixa (local, quem escreve na cópia já nega serviço por outros meios; nada some calado), mas é defeito provado contra a garantia que o pedido pediu ("o descritor não vaza") e regressão do próprio PR. Correção mínima (esforço P, dono `tech-lead`):
```
fd = os.open(arq, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
try:
    if not stat.S_ISREG(os.fstat(fd).st_mode):
        raise OSError(f"{arq.name}: não é arquivo regular")
    f = os.fdopen(fd, "rb")
except BaseException:
    os.close(fd)
    raise
with f:
    bruto = f.read(TETO_DO_ARQUIVO + 1)
```
Com isso o diretório passa a avisar `(OSError)`, como o E1.491 e o review já supunham; o M1 da spec muda de linha (o `de` do mutante segue a nova linha do `S_ISREG`).

A2. Evidência: `FifoEmPedidos` (`tests/test_forge_dono.py:867-891`) só cobre FIFO; o ataque 5 do E1.490 pedia o diretório nos dois sítios. Sem esse teste, o A1 nasceu sem vermelho. Esforço P, dono `qa-engineer` (teste) e `tech-lead` (spec).

Fora do delta (vira cartão, sem achado aqui): `KANBAN.md` não regular é pulado calado pelo `is_file()` em `:640` e `:742`, anterior ao PR; já registrado como A1 no parecer de review.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, sonda local (`sonda_v049.py` na área de rascunho, ambiente mínimo, prazo de 20 s: FIFO, diretório, link para fora, link para FIFO, contagem de fd), `tests.test_forge_dono`, `gh run list`. Varredura de segredo não se aplica (sem credencial no diff). Socket e dispositivo não rodaram (o sandbox recusa `socket(AF_UNIX)` e `mknod`); valem pela mesma guarda `S_ISREG`.
