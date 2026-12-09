---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-release-abre-pedido
commit: c0f408991c7f488cb036ca6ca2f4475c347b7ec9
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-09
---
# Review de segurança: v049 (E1.1146, PR 1357, RELEASE-ABRE-PEDIDO-PELA-FERRAMENTA fatia 1)

Base 9d7aca27, código no c0f40899; cópia própria por `forge-copia clone ... --revisao`. Sondas em fixtures descartáveis no scratchpad, `python3 -I`.

- ci: c0f408991c7f488cb036ca6ca2f4475c347b7ec9 verde (check-runs do commit: as 10 partes da suíte, bateria, instalação, teto de pulados, catraca e catraca (conferência) em success)

## Gatilhos
Gatilhos: escrita de arquivo a partir de entrada (nome derivado de --versao), conteúdo gerado a partir de entrada (--depende-de e o pedido anterior)

## Achados
- A1 (bloqueante) scripts/abrir-pedido-release.py:16 · concordo com o A1 de review e QA e amplio: `\d` (linhas 16 e 18) deixa um segundo pedido da mesma versão coexistir (`𝟎.49.5`, `０.49.5` ao lado de release-0.49.5.md, rc 0, S1) e um release-*.md homóglifo vencer o max e ditar o Depende de (S2). Use `[0-9]` nas duas.
- A2 (recomendado) scripts/abrir-pedido-release.py:71 · a origem aceita qualquer entrada do diretório: FIFO release-9.9.9.md trava o script (S3), link lê arquivo de fora; ilegível sai 1 com traceback. Filtre `is_file() and not is_symlink()` e mapeie OSError e UnicodeDecodeError para Recusa (rc 2).
- A3 (recomendado) scripts/abrir-pedido-release.py:96 · versão de 300 dígitos sai 1 com traceback (ENAMETOOLONG), o rc de "já existe"; zeros à esquerda (0.049.5) duplicam o pedido da 0.49.5. Na mesma troca do A1: `(0|[1-9][0-9]{0,5})` por parte e OSError do open em Recusa.
- A4 (recomendado) scripts/abrir-pedido-release.py:86 · não explorável: a checagem de link vê só o último componente da pasta (link intermediário grava pelo link) e há janela entre o is_symlink e o open; quem planta o link já escreve na pasta do operador. Só registro.

## Sondas
- S1 · `abrir-pedido-release.py --versao 𝟎.49.5 --pedidos <fixture com release-0.49.4.md e release-0.49.5.md>` · espera: rc=2, nada gravado · obtido: rc=0, release-𝟎.49.5.md gravado ao lado de release-0.49.5.md
- S2 · `abrir-pedido-release.py --versao 0.49.6 --pedidos <fixture com release-0.49.4.md (v049) e release-𝟗.99.99.md (veneno)>` · espera: Depende de: v049 · obtido: rc=0, Depende de: veneno
- S3 · `abrir-pedido-release.py --versao 0.49.5 --pedidos <fixture com FIFO release-9.9.9.md>` · espera: rc=2 · obtido: sem saída até o timeout de 3 s

## Detalhe dos achados
- **A1** · média · evidência scripts/abrir-pedido-release.py:16 e :18 (S1, S2). Caminho: quem roda o script (o Jarvis ou o tech-lead na abertura da release) recebe a versão colada de texto com dígito de compatibilidade; o pedido sai com id e branch `melhoria/release-𝟎.49.5` que nenhum leitor `[0-9]` acha, ao lado do pedido verdadeiro, e o O_EXCL não barra (nome diferente). Com o RELEASE em `\d`, um arquivo homóglifo na pasta passa a ser a "maior versão" (int() aceita dígitos Unicode) e define o `Depende de:` do pedido seguinte. Não há travessia: `\d` só casa dígitos (categoria Nd), sem `/`, `.` extra nem separador; `0.49.5/..`, `../0.4.5`, `٠/٠.٤.٥` e o separador decimal árabe saem 2 e nada é gravado fora da pasta. Correção mínima: `[0-9]` em VERSAO (linha 16) e em RELEASE (linha 18), ou `re.ASCII` nas duas, e `𝟎.49.5`, `١.٢.٣`, `１.２.３` no subTest do ataque 3 e um release-*.md homóglifo no teste da ordem numérica. Esforço P. Dono: autor da fatia (E1.1140).
- **A2** · baixa · evidência :71 a :74 (S3). Caminho: entrada que não é arquivo regular na pasta de pedidos (FIFO, link, pasta) trava ou derruba a abertura; o link lê arquivo de fora, mas só um token que casa PEDIDO chega ao texto, por isso sem vazamento relevante. Correção mínima: no filtro da linha 71, `p.is_file() and not p.is_symlink()`; envolver o read_text em try e levantar Recusa em OSError e UnicodeDecodeError (cobre o A2 de review e QA). Esforço P. Dono: autor.
- **A3** · baixa · evidência :16 e :96. Caminho: erro de digitação do operador vira traceback com rc 1, lido como "já existe" por quem automatiza; zeros à esquerda abrem segundo pedido para a mesma versão (mesma tupla no max). Correção mínima: forma `(0|[1-9][0-9]{0,5})\.(0|[1-9][0-9]{0,5})\.(0|[1-9][0-9]{0,5})` e `except OSError` no open da linha 96 levantando Recusa. Esforço P. Dono: autor.
- **A4** · informativa, `não explorável:` registrado no achado. O O_NOFOLLOW só cobre o último componente; O_EXCL já não segue link no alvo (conferido por review e QA). Endurecer exigiria `os.open(pasta, O_DIRECTORY|O_NOFOLLOW)` e `dir_fd` no iterdir e no open, e recusaria cópias legítimas sob caminho com link; não vale a troca agora.

O resto confere:
- Injeção de linha: o texto gravado vem só do MODELO; a versão passa por VERSAO.fullmatch (sem `\n`, `\r`, U+2028) e o id por PEDIDO.fullmatch (ASCII explícito), venha de --depende-de ou do pedido anterior (DEPENDE captura `\S+` e depois passa pelo PEDIDO).
- Escrita: O_CREAT|O_EXCL|O_NOFOLLOW, modo 0644; nunca sobrescreve; o nome é `release-` + versão validada + `.md`, sem separador.
- Nunca commita nem envia: o script não importa subprocess nem chama git, rede ou shell.
- Não afrouxa regra: nada muda em tests/config.json, docs/regras, hooks ou .githooks; a entrada nova em CITACOES_CONHECIDAS (tests/test_reval_delta.py) é a contagem exata (1 linha do script cita `docs/retrospectivas/`, a E2.5 do MODELO), e citação nova faria 2 e reprova; a linha do mapa em bin/forge-testes só acrescenta testes.
- Teste do item: tests.test_abrir_pedido_release, 8 OK neste head (um módulo, `FORGE_SUITE_PROCS=1`).

## Parecer
Reprovado por A1. Correção mínima para a volta, num commit: `[0-9]` (com a forma sem zeros à esquerda e teto de dígitos do A3) em VERSAO e RELEASE; filtro de arquivo regular e Recusa para OSError e UnicodeDecodeError na origem (A2) e no open (A3); casos de S1 a S3 nos testes. A2 e A3 são recomendados de segurança e voltam com o A1; o A4 fica registrado como não explorável. Na revalidação leio `forge-check parecer delta docs/security/v049-release-abre-pedido.md`.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Revisão estática e sondas locais; varredura de segredos e de dependências não se aplica ao delta (script novo de biblioteca padrão, sem segredo nem dependência).
