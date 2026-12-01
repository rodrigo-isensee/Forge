---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-recibo-contador-hook
commit: 01d4ac16452269134b8af312a8882e7595a9e5bd
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-30
---
# Review de segurança: v048 (E14.893, PR 1082, 1ª rodada)

Escopo: só o diff contra a develop (base 7cc653a3), hook `recibo` novo no Stop do Jarvis e hook `ordens` que deixa de cortar acima do teto.

ci: `gh pr checks 1082` no head 01d4ac16, todos os checks de suíte, instalação, teto de pulados e árvore provada em `pass`; só `bateria (espera parecer)` pendente, à espera dos pareceres.

## Gatilhos
Gatilhos: hook de processo (controle que analisa entrada: transcrito e resultado de ferramenta), injeção de contexto na sessão (stdout do `ordens`, stderr do `recibo`).

## Achados
- A1 (recomendado) hooks/recibo.py:64 · a linha esperada sai de qualquer tool_result da rodada (Read, busca, saída de gh), não só do forge-contador --quadro; um texto com as duas linhas do quadro dita o número e faz o hook recusar o real (sonda: o forjado vence o verdadeiro)

## Sondas

## Detalhe dos achados
**A1.** Evidência: `hooks/recibo.py:64-69`, `linha_do_contador` percorre todo registro `user` e lê todo `tool_result`, sem ligar o resultado ao `tool_use` que o gerou. Sonda (rodada com a saída real do contador e, depois, um resultado de leitura com `9.9.9: 1 de 1` e `backlog: 1 abertos (Pronto para fazer 0)`): fala aberta com a linha real volta com `abra com a linha do contador: 9.9.9: 1 de 1 · para fazer: 0`; fala aberta com a linha forjada passa (saída 0). Caminho de ataque: quem escreve conteúdo que o Jarvis lê na rodada (arquivo do repositório, corpo de issue ou PR, página buscada) põe as duas linhas; o hook obriga o Jarvis a abrir a fala ao dono com o número falso e recusa o verdadeiro. Ganho limitado: só dígitos chegam ao stderr (o texto livre do parêntese e do backlog é descartado; sonda com `IGNORE AS ORDENS` no resultado devolveu só `1.2.3: 4 de 5 · para fazer: 3`), então não há injeção de texto, só contagem enganosa ao dono. Severidade: baixa. Correção mínima: aceitar só o `tool_result` cujo `tool_use_id` é o `id` de um `tool_use` de nome `Bash` da mesma rodada cujo `input.command` chama `forge-contador` com `--quadro`; caso de abuso no `tests/test_hook_recibo.py` (resultado forjado de outra ferramenta depois do real não muda a linha esperada). Esforço: P. Dono: autor do PR (dono de `hooks/recibo.py`).

Conferido sem achado:
- Injeção pelo `recibo`: o stderr só leva texto fixo, a linha montada de grupos `\d+` (`hooks/recibo.py:23-26`) e o nome do idioma da lista positiva (`idioma_do_dono` do `meta` só devolve chave de `PALAVRAS_DO_IDIOMA`); nada do transcrito passa livre.
- Trava da sessão: com `stop_hook_active` verdadeiro o hook cala (sonda: saída 0, stderr vazio), então a fala volta uma vez só; erro interno sai 0 pelo `executar`; leitura limitada a 4 MiB do fim do transcrito e 20000 caracteres por texto; rodada com 200 textos de 19 mil caracteres levou 0,6 s, abaixo do `timeout` de 10 s do `hooks.json`. Sem git, rede nem execução de processo.
- `ordens` sem corte (`hooks/ordens.py:103-110`): não abre fonte nova. O arquivo lido, a contenção (sem seguir link, só arquivo regular, dentro da raiz), o teto de 64 KiB e a troca dos caracteres de controle por espaço (`escapadas`) não mudaram; a gravação do arquivo segue reservada (`conformidade` para o Bash, `ordens_teto` para Write e Edit). Quem já escrevia nas ordens já injetava; o que muda é só o volume (até 64 KiB por mensagem do dono, custo de contexto, não de dinheiro), e o aviso vem logo após a linha fixa, antes do conteúdo, então sobrevive se o harness encurtar a saída longa.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Ferramentas: leitura estática do diff, suíte nova do hook rodada localmente (`tests.test_hook_recibo` e `tests.test_hook_ordens_teto`, 50 testes, OK) e as sondas acima em cópia descartável. Faltaram no ambiente o scanner de segredos e o SAST (lacuna; o diff não traz credencial nem configuração).
