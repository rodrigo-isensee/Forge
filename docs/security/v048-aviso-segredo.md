---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-aviso-segredo
commit: c8501e289d93bf2fcacd8400c218a749c5d7d18c
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-30
---
# Review de segurança: v048 (E14.890, PR 1078, aviso de segredo colado)

1ª rodada, diff `develop...c8501e28` (13 arquivos; código: `hooks/aviso_segredo.py` e o registro em `hooks/hooks.json`). CI: `gh pr checks 1078` no head c8501e28 com as 5 partes da suíte, a bateria, a instalação e a catraca em `pass`; só `bateria (espera parecer)` pendente, à espera dos pareceres.

## Gatilhos
Gatilhos: hook novo do Forge (UserPromptSubmit), tratamento de segredo do usuário.

## Achados

## Sondas

## Detalhe dos achados
Sem achado. O que foi conferido, com evidência:

- **Valor nunca repetido na saída:** a única saída é `hooks/aviso_segredo.py:46`, `systemMessage` montado só com os nomes fixos de `PADROES` (`:16-24`) e o texto fixo `AVISO` (`:25`); nenhum trecho do `prompt` entra. Sem `additionalContext` nem `decision` (o modelo não recebe nada novo, ADR 0003). Sonda local em projeto temporário: mensagem com token de forja e chave `sk-` com segmentos e com cabeçalho de chave privada deu código 0, aviso só com os tipos e stderr vazio.
- **Valor nunca gravado, nem em erro:** o hook não abre arquivo; o erro da busca vira `RuntimeError(f"achados: {type(erro).__name__}") from None` (`:43-44`), e o `registrar_erro` do `_comum` grava só `tipo: str(erro)`, que aí é o nome do tipo. Erro antes do `principal` (entrada malformada ou bytes inválidos) cai no `json.loads` do `executar`, cuja mensagem leva só posição, nunca o conteúdo; sonda com JSON truncado contendo a chave gravou `JSONDecodeError: Unterminated string starting at: line 1 column 144 (char 143)`. Varredura dos arquivos criados no projeto da sonda (`.forge/run/erros.log`, `.gitignore`): nenhum traz o valor. `falhar_fechado` não age (`critico` é None), então nada do `bruto` é lido de novo. Teste: `tests/test_hook_aviso_segredo.py:121-130` e `:94`.
- **Nunca bloqueia:** saída 0 em todos os ramos (corpus `tests/hooks/aviso_segredo/*.json`); fora de projeto do Forge e do clone, silêncio (`:39`, fixture `sem-forge-versao.json` com `sem_run`).
- **Custo da entrada livre (ReDoS):** leitura cortada em `TETO_DA_LEITURA` (`:15`, `:31`). As formas com quantificador aninhado (`:22` `sk-(?:...-)*...{20,}` e `:23` `BEGIN (?:[A-Z0-9]+ )*PRIVATE`) ficaram lineares na sonda local: entradas adversariais de ~100 mil caracteres (segmentos `a-` repetidos, só hífens, `-----BEGIN ` seguido de 50 mil palavras sem fecho, milhares de prefixos curtos de cada emissor) levaram de 4 a 19 ms cada. Teste de orçamento: `tests/test_hook_aviso_segredo.py:165`.
- **Registro:** `hooks/hooks.json` com `python3 -s -E` e `timeout` 10, igual aos vizinhos.
- **Repositório sem chave:** o corpus monta as formas por partes (`tests/test_hook_aviso_segredo.py:22-33`); a única forma literal nas fixtures é a chave de exemplo publicada na documentação da AWS, marcada `forge:exemplo`.

Observação sem caminho de ataque (não é achado, R-SEGURANCA proporcional): a cobertura é de higiene, não um controle; formas sem prefixo de emissor (JWT, chaves com prefixo de outros emissores, senha em URL) não avisam, e `sk-` seguido de 20 hífens avisa por engano. A mensagem já está na conversa quando o hook roda; falso negativo não expõe nada a mais. Ampliar a lista, se o dono quiser, é melhoria futura.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura estática, o teste novo (`tests/test_hook_aviso_segredo.py`, 12 testes OK localmente) e duas sondas locais (vazamento na saída e no erros.log; tempo das formas). O varredor de segredos do histórico não está no PATH desta estação (lacuna registrada); a conferência equivalente foi a leitura do diff e das fixtures. A suíte inteira vale pelo CI do PR 1078.
