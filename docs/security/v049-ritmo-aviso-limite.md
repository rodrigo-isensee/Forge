---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-ritmo-aviso-limite
commit: b39ab03f43c9bc8deec02ee41087f38a4bc455ec
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-12
---
# Review de segurança: v049 (E1.1708, PR 1424, revalidação da volta 1)

- ci: b39ab03f43c9bc8deec02ee41087f38a4bc455ec verde

Run 49054080380 (headSha b39ab03f, success, `instalação (python 3.14)` incluída). Depois de b39ab03f o PR só tem os pareceres de QA (59e673d5) e de review (b72e92ee), sem código.

## Gatilhos
Gatilhos: leitura de arquivos locais fora do repositório (`~/.claude/projects`), entrada não confiável lida por analisador (linhas JSONL).

## Delta lido
`forge-check parecer delta` (b65d73de..b39ab03f): no domínio só `bin/forge-ritmo` (+6/-3, `:149-150`, `:162-166`); os testes e as specs de mutantes ficam fora do domínio (as specs fora da lista do brief do autor são aceitas, conforme o brief).

## Achados anteriores
- A1 (bloqueante) corrigido: `bin/forge-ritmo:162` lê o id dentro do try; `:166` só usa id `str` na chave e passa `requestId` por `str()`, sempre hasheável. Sonda S1 de novo (id lista, id objeto, requestId objeto): `limite da conta: 0% de 1000`, sem queda. Teste: `test_id_ou_request_id_fora_de_texto_nao_derruba`.
- A2 (bloqueante) corrigido: `RecursionError` no except de `:163`. Sonda S2 de novo (200 mil `[`): `não medido`, sem queda; varredura de `requestId` aninhado de 1 a 3000 níveis por `main([])`: rc 0 (o `str()` de `:166` não recursa além do que o `json.loads` aceitou). Teste: `test_aninhamento_fundo_nao_derruba`.
- A3 (recomendado) corrigido: `:149-150` devolve None se a pasta de sessões é link. Sonda de novo (pasta-link para um alvo com 7 tokens): `não medido`, o alvo não é lido. Teste: subcaso `pasta link` de `test_uso_sem_leitura_nao_medido` (troca a própria pasta do projeto, `arquivo.parent.parent.parent`).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Sondas locais em Python (`python3 -I`, casa trocada por pasta temporária, sem rede); `tests/test_ritmo.py` local: 38 testes OK. Sem varredura de segredos nem SAST: o delta não traz configuração, dependência nem segredo.
