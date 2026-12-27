---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-vigiar-ci-piso-e-espera
commit: 80c2261e2fd261ce3a824571472ab7892bf485a2
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-27
---
# Review: v049-vigiar-ci-piso-e-espera (PR 1840, E1.4151)

Revalidação do que mudou desde `e6e6d153`, aprovado na 1.ª rodada (E1.4134), no head `80c2261e`, em cópia de revisão própria, por instância que não é a autora. O texto da 1.ª rodada está no histórico deste arquivo.

- ci: 80c2261e2fd261ce3a824571472ab7892bf485a2 verde
- ci, detalhe: no head, as 10 partes da suíte, as 4 pernas de mutação das specs do diff, passos, verificações longas, python 3.14, instalação e teto de pulados em `success`. Vermelhos só `bateria` e `bateria (pareceres)`, que esperam parecer, e `catraca` com a conferência dela, que espera o rótulo do dono
- testes do diff, rodados aqui: `tests/test_vigiar_ci.py`, 67 OK; `tests/test_vigiar_ci_manifesto.py`, 8 OK
- mutantes: as mudanças nas specs conferidas por leitura contra as guardas; a execução citada é a do CI, não repeti

## O delta lido
`forge-check parecer delta`: o commit `993c9932`, nos arquivos `bin/forge-vigiar-ci`, `skills/esperar-estado/envio-longo.md`, `changelog.d/v049-vigiar-ci-piso-e-espera.md`, `tests/test_vigiar_ci.py` e quatro specs em `tests/mutantes/`. O merge da `develop` (`80c2261e`) não alterou o programa, o guia, o teste nem as specs. O critério é o mesmo da 1.ª rodada.

## Os recomendados
- **UNKNOWN fora da conta de exigido ausente (A1 do review e do QA): resolvido.** `bin/forge-vigiar-ci:367` só soma com `faltam` não vazio. Pela leitura de `veredito`, o verde à espera do `mergeable` é o único caso de releitura com check do CI no rollup, nada em andamento e nada faltando; os outros seguem contando. A espera continua com prazo: o UNKNOWN com CI verde encerra na 10.ª leitura e o total, em 720. O teste novo (linha 741) cobre a conta zerada e o prazo total, e um mutante declarado tira a guarda.
- **Frase no verde com a proteção não lida (A1 da segurança): resolvido.** `bin/forge-vigiar-ci:356` põe a dúvida na linha `fim=verde; ...`, com código 0. Sem nenhum exigido conhecido, segue `fim=incerto` e 4. O nome da base passa por `escapar`. Busquei `fim=verde` e `vigiar-ci` em `bin/`, `hooks/`, `scripts/`, `.github/`, `.githooks/`, `agents/`, `skills/`, `stacks/` e `templates/`: nenhum programa compara a linha.
- **Guia (A2 do review): resolvido.** A lista de saídas de `envio-longo.md` traz o `fim=incerto` (4), e o parágrafo dos exigidos explica o verde com dúvida. O texto bate com o programa.
- **Nome do teste (A3 do review): resolvido.** O teste da linha 480 diz o que confere, e `tests/mutantes/v052-vigia-rollup-vazio.json` cita o nome novo. O antigo só resta em pareceres passados.

Os demais recomendados do QA e da segurança ficaram fora, e o corpo do PR os declara.

## Afrouxamento
afrouxamento real: não. A catraca pede o rótulo porque `test_protecao_sem_permissao_avisa_e_segue` trocou o valor esperado, de `fim=verde` para a linha com a dúvida. A comparação segue exata, e o código 0 e o aviso em stderr seguem conferidos: a saída diz mais do que dizia. A conta da parcial anda em menos casos, mas isso só adia o `fim=incerto`, dentro dos tetos de 10 e de 720 leituras, e nunca produz verde. O rótulo segue sendo decisão do dono.

## Parecer
Aprovado, sem achado novo. Os ajustes pedidos pelas três revisões estão certos, com teste de comportamento e CI do head verde fora dos agregadores que esperam parecer ou rótulo.
