---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-brief-papel-sem-bash
commit: fc52ed2f40a409b2351f5f308fe27fdce75f01cb
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-20
---
# Review de segurança: v049 (brief a papel sem Bash, PR 1623), revalidação

Gatilhos: controle do Forge (bin/forge-check, gerador de brief)

Delta lido (`forge-check parecer delta`, 4c2269f3..fc52ed2f, sem o que veio da develop): no domínio, `bin/forge-check` (`destino_sem_bash`, bin/forge-check:7432-7449) e `bin/forge-testes` (só a lista de testes do mapa, linha 184, que repete a entrada já presente na develop); fora do domínio, o teste e a spec de mutantes da volta. O código da volta é 42831693; depois vieram só o merge da develop e o parecer de QA. CI do head fc52ed2f verde (run 50681552798, as 10 partes da suíte, mutação e instalação), fora `bateria (espera parecer)` e `catraca (espera rótulo)`.

**Afrouxamento real: não.** A volta só aperta: `destino_sem_bash` passa a devolver False (mantém as provas de comando) para toda grafia de `tools:` que não seja lista de nomes nus por vírgula (bin/forge-check:7446-7448). O portão (forma do selo e conferente) segue sem mudança desde a 1ª rodada.

Achados anteriores:
- A1 (recomendado, bin/forge-check:7445): **atendido**. Sonda local da função com `agente_no_plugin` trocado por arquivo de teste: vazio, lista YAML em linha e em bloco, aspas, separação por espaço, `*`, vírgula final e comentário dão False; vírgula com Bash, `Bash(git:*)` e CRLF com Bash dão False; vírgula sem Bash, CRLF sem Bash e nome de ferramenta de servidor dão True. `tests/test_brief_gerar_sem_bash.py` rodado: 5 testes, verdes; a spec de mutantes do diff passou no CI.

Resíduo fora do delta (vira cartão, não achado; G1.2): `tools:` repetido no cabeçalho é lido pela primeira ocorrência (bin/forge-check:7443, linha sem mudança), e frontmatter sem fechamento é lido inteiro (bin/forge-check:7441). Não explorável: só com edição revisada de `agents/`, e cabeçalho assim já é agente malformado. Correção proposta no cartão: falhar fechado com mais de um `tools:` ou sem o `---` de fechamento.

## Achados

## Sondas

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: `forge-check parecer delta`, leitura do diff, teste novo rodado, sonda local da função; suíte inteira pelo CI do head. Sem varredura de segredos ou de dependências: o delta não toca dependência nem configuração com credencial.
