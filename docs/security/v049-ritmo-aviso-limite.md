---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-ritmo-aviso-limite
commit: b65d73de95be5d3ea6f9021f83b175c73ac969ff
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-12
---
# Review de segurança: v049 (E1.1699, PR 1424)

- ci: b65d73de95be5d3ea6f9021f83b175c73ac969ff verde

Run 49050222805 (headSha b65d73de, success). O head do PR é 54a41661, só com o parecer de review depois de b65d73de (diff: `docs/reviews/v049-ritmo-aviso-limite.md`, nenhum código); o run 49052007026 desse head está verde, fora `bateria (espera parecer)`, que espera este parecer.

## Gatilhos
Gatilhos: leitura de arquivos locais fora do repositório (sessões do Claude Code em `~/.claude/projects`), entrada não confiável lida por analisador (linhas JSONL).

## Conferido
- Sem rede e sem serviço pago (R-CUSTO): o diff só acrescenta `datetime` e `re`; nenhuma chamada nova de rede nem de processo (`bin/forge-ritmo:135-183`).
- Só a pasta do projeto (M8.1 da proposta `forge-check-lote`): `bin/forge-ritmo:147` troca todo não alfanumérico por `-`; `/a/../../etc` vira `-a-------etc`, sem travessia; nunca lista `~/.claude/projects` inteira.
- Nada gravado: o modo sem valor só imprime; sonda com mtime de cada arquivo antes e depois, nenhum mudou. `test_modo_que_grava_o_ritmo_fica_igual` cobre o modo que grava.
- Link de arquivo não é seguido (`:151`) e pasta-link dentro da pasta do projeto não é percorrida (sonda: uso `None`). Bytes inválidos (`errors="replace"`), timestamp sem fuso, `usage` fora de objeto, número de 4000 dígitos: sem queda.
- Arquivo grande: 300 mil linhas em 6,2 s, memória por linha.
- Saída só com números (soma e limite): nenhum conteúdo da transcrição vai à tela.

## Achados
- A1 (bloqueante) bin/forge-ritmo:163 · `message.id` ou `requestId` lista/objeto numa linha da sessão faz a chave da tupla não hasheável: TypeError fora do try, `forge ritmo` cai com traceback. Contra o requisito do brief (malformado não derruba). Correção: chave dentro do try ou só str/int.
- A2 (bloqueante) bin/forge-ritmo:156 · linha JSON com aninhamento fundo (200 mil `[`) levanta RecursionError, que não está em `:160`; `forge ritmo` cai. Contra o requisito do brief (malformado não derruba). Correção: incluir RecursionError no except de `:160`.
- A3 (recomendado) bin/forge-ritmo:149 · a pasta de sessões do projeto, se for link, é seguida pelo rglob (sonda: lê o alvo, uso 7); o brief pede link não seguido. Correção: `pasta.is_symlink()` devolve None antes do rglob, com teste.

## Sondas
- S1 · sessão com a linha `{"timestamp":"<agora>","message":{"id":[1],"usage":{"input_tokens":5}}}` e `limite_conta` 1000, `main([])` · espera: `limite da conta:` e rc 0 · obtido: main() levantou TypeError (unhashable type: 'list')
- S2 · sessão com a linha `"[" * 200000 + "]" * 200000` e `limite_conta` 1000, `main([])` · espera: `limite da conta:` e rc 0 · obtido: main() levantou RecursionError

## Detalhe dos achados
- A1 e A2: caminho de ataque fraco (as transcrições são escritas pelo próprio Claude Code na casa do usuário; quem as altera já tem a conta), severidade baixa, mas é defeito provado contra o requisito explícito do brief; bloqueia pelo requisito, não pela exploração. Correção mínima, em `bin/forge-ritmo` (esforço P, dono: o autor do PR, `tech-lead`): mover o cálculo da chave de `:163` para dentro do try de `:155-161` (ou aceitar só `id`/`requestId` str ou int) e acrescentar `RecursionError` à tupla de `:160`; um teste por caso em `AvisoLimiteConta` (`id` lista, `requestId` objeto, aninhamento fundo), cada um afirmando rc 0 e sem `Traceback`.
- A3: severidade baixa (só o dono da casa cria o link; a saída é um número). Correção mínima: `if pasta.is_symlink(): return None` antes de `:149`, com um subcaso `pasta link` em `test_uso_sem_leitura_nao_medido`. Esforço P, dono `tech-lead`.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Sondas locais em Python com a casa do usuário trocada por mock (sem rede). Sem varredura de segredos nem SAST: o diff não traz configuração, dependência nem segredo. Teste de pasta sem permissão não vale aqui (sessão como root).
